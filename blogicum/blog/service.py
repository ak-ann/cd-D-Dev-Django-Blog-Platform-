from django.core.paginator import Paginator
from django.db import models
from django.db.models import Count
from django.utils import timezone

from .constants import POSTS_PER_PAGE
from .models import Post


def get_published_posts(queryset=None, count_comments=True, for_user=None):
    """Возвращает QuerySet с опубликованными постами."""
    if queryset is None:
        queryset = Post.objects

    queryset = queryset.select_related('category', 'author', 'location')

    published_conditions = models.Q(
        is_published=True,
        category__is_published=True,
        pub_date__lte=timezone.now()
    )

    if for_user is None or not for_user.is_authenticated:
        queryset = queryset.filter(published_conditions)
    else:
        queryset = queryset.filter(
            models.Q(author=for_user) | published_conditions
        )

    if count_comments:
        queryset = queryset.annotate(comment_count=Count('comments'))

    return queryset.order_by('-pub_date')


def get_paginated_page(request, queryset, per_page=POSTS_PER_PAGE):
    """Создает пагинатор и возвращает страницу для заданного QuerySet."""
    paginator = Paginator(queryset, per_page)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)
