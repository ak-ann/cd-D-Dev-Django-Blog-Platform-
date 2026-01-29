from django.contrib import admin

from .models import Category, Comment, Location, Post


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'slug',
        'is_published',
        'created_at'
    )
    list_editable = ('is_published',)
    search_fields = ('title', 'description')
    list_filter = ('is_published', 'created_at')
    list_display_links = ('title',)
    prepopulated_fields = {'slug': ('title',)}


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'is_published',
        'created_at'
    )
    list_editable = ('is_published',)
    list_filter = ('is_published', 'created_at')
    search_fields = ('name',)
    list_display_links = ('name',)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'author',
        'category',
        'location',
        'pub_date',
        'is_published',
        'created_at'
    )
    list_editable = ('is_published',)
    list_filter = (
        'category',
        'location',
        'is_published',
        'pub_date'
    )
    search_fields = ('title', 'text')
    list_display_links = ('title',)
    date_hierarchy = 'pub_date'
    raw_id_fields = ('author',)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = (
        'text',
        'author',
        'created_at'
    )
    list_filter = (
        'created_at',
        'post__category',
    )
    search_fields = (
        'text',
        'author__username',
        'post__title',
    )
    list_display_links = ('text',)
    date_hierarchy = 'created_at'
    raw_id_fields = ('author', 'post')
