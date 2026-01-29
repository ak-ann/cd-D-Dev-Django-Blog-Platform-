from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import CommentForm, PostForm, UserEditForm
from .models import Category, Comment, Post
from .service import get_paginated_page, get_published_posts

User = get_user_model()


def profile(request, username):
    """Страница профиля пользователя."""
    profile_user = get_object_or_404(User, username=username)

    is_owner = request.user == profile_user

    posts_list = get_published_posts(
        queryset=profile_user.posts.all(),
        for_user=request.user if is_owner else None
    )

    page_obj = get_paginated_page(request, posts_list)

    context = {
        'profile': profile_user,
        'page_obj': page_obj,
    }
    return render(request, 'blog/profile.html', context)


@login_required
def edit_profile(request):
    """Редактирование профиля пользователя."""
    form = UserEditForm(request.POST or None, instance=request.user)
    if form.is_valid():
        form.save()
        return redirect('blog:profile', username=request.user.username)

    return render(request, 'blog/create.html', {'form': form})


def index(request):
    """Отображает главную страницу со списком постов."""
    posts = get_published_posts()

    page_obj = get_paginated_page(request, posts)

    context = {
        'post_list': page_obj,
        'page_obj': page_obj,
    }
    return render(request, 'blog/index.html', context)


def post_detail(request, post_id):
    """Детальная страница поста."""
    posts_qs = get_published_posts(
        queryset=Post.objects.filter(pk=post_id),
        for_user=request.user
    )

    post = get_object_or_404(posts_qs)

    post = posts_qs.first()
    comments = post.comments.select_related('author').order_by('created_at')
    form = CommentForm()

    context = {
        'post': post,
        'comments': comments,
        'form': form,
    }
    return render(request, 'blog/detail.html', context)


def category_posts(request, category_slug):
    """Отображает страницу с постами определенной категории."""
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True
    )

    posts = get_published_posts(
        queryset=Post.objects.filter(category=category),
    )

    page_obj = get_paginated_page(request, posts)

    context = {
        'category': category,
        'page_obj': page_obj,
    }
    return render(request, 'blog/category.html', context)


def profile_redirect(request, username):
    """Перенаправляет на профиль пользователя в приложении users."""
    return redirect('users:profile', username=username)


@login_required
def create_post(request):
    """Отображает страницу создания нового поста."""
    form = PostForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user

        post.pub_date = timezone.now()

        post.save()
        messages.success(request, 'Пост успешно создан!')
        return redirect('blog:profile', username=request.user.username)

    messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    context = {'form': form}
    return render(request, 'blog/create.html', context)


def edit_profile_redirect(request, username):
    """Редирект на профиль пользователя в приложении users."""
    return redirect('users:edit_profile', username=username)


@login_required
def edit_post(request, post_id):
    """Редактирование поста.Только автор может редактировать."""
    post = get_object_or_404(Post, id=post_id)

    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post.id)

    form = PostForm(request.POST or None, request.FILES or None, instance=post)
    if form.is_valid():
        form.save()
        messages.success(request, 'Пост успешно обновлён!')
        return redirect('blog:post_detail', post_id=post.id)

    context = {
        'form': form,
    }
    return render(request, 'blog/create.html', context)


@login_required
def delete_post(request, post_id):
    """Удаление поста."""
    post = get_object_or_404(Post, id=post_id)

    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post.id)

    if request.method == 'POST':
        post.delete()
        messages.success(request, 'Пост успешно удалён!')
        return redirect('blog:profile', username=request.user.username)

    return render(
        request,
        'blog/create.html',
        {'form': PostForm(instance=post), 'is_delete': True}
    )


@login_required
def add_comment(request, post_id):
    """Добавление комментария."""
    posts_qs = get_published_posts(
        queryset=Post.objects.filter(pk=post_id),
        for_user=request.user
    )

    post = get_object_or_404(posts_qs)

    form = CommentForm(request.POST or None)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        return redirect('blog:post_detail', post_id=post_id)

    return redirect('blog:post_detail', post_id=post_id)


@login_required
def edit_comment(request, post_id, comment_id):
    """Редактирование комментария."""
    comment = get_object_or_404(Comment, id=comment_id, post_id=post_id)

    if comment.author != request.user:
        return HttpResponseForbidden("Доступ запрещен")

    form = CommentForm(request.POST or None, instance=comment)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)

    return render(request, 'blog/comment.html', {
        'form': form,
        'comment': comment,
    })


@login_required
def delete_comment(request, post_id, comment_id):
    """Удаление комментария."""
    comment = get_object_or_404(Comment, id=comment_id, post_id=post_id)

    if comment.author != request.user:
        return HttpResponseForbidden("Доступ запрещен")

    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)

    return render(request, 'blog/comment.html', {
        'comment': comment,
    })
