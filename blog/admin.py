from django.contrib import admin

from .models import Category, Comment, Post, Tag


@admin.register(Category, Tag)
class NameAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'author', 'published', 'publish_at')
    list_editable = ('published',)
    list_filter = ('published', 'category')
    search_fields = ('title', 'summary')
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ('tags',)
    exclude = ('author',)

    def save_model(self, request, obj, form, change):
        if not change:
            obj.author = request.user
        super().save_model(request, obj, form, change)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('post', 'user', 'approved', 'created')
    list_filter = ('approved',)
    search_fields = ('text', 'user__username')
    autocomplete_fields = ('post', 'user')
    actions = ('approve',)

    @admin.action(description='تایید دیدگاه های انتخاب شده')
    def approve(self, request, queryset):
        self.message_user(request, '{} دیدگاه تایید شد'.format(queryset.update(approved=True)))
