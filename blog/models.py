from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django_ckeditor_5.fields import CKEditor5Field


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='نام')
    slug = models.SlugField(max_length=100, unique=True, allow_unicode=True, verbose_name='اسلاگ')

    class Meta:
        ordering = ('name',)
        verbose_name = 'دسته بندی'
        verbose_name_plural = 'دسته بندی ها'

    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name='نام')
    slug = models.SlugField(max_length=50, unique=True, allow_unicode=True, verbose_name='اسلاگ')

    class Meta:
        ordering = ('name',)
        verbose_name = 'تگ'
        verbose_name_plural = 'تگ ها'

    def __str__(self):
        return self.name


class PostQuerySet(models.QuerySet):
    def published(self):
        return self.filter(published=True, publish_at__lte=timezone.now()).select_related('author', 'category')


class Post(models.Model):
    title = models.CharField(max_length=200, verbose_name='عنوان')
    slug = models.SlugField(max_length=200, unique=True, allow_unicode=True, verbose_name='اسلاگ')
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='posts',
                               verbose_name='نویسنده')
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='posts', verbose_name='دسته بندی')
    tags = models.ManyToManyField(Tag, blank=True, related_name='posts', verbose_name='تگ ها')
    image = models.ImageField(upload_to='blog/%Y/%m/', verbose_name='تصویر')
    summary = models.CharField(max_length=500, verbose_name='خلاصه')
    body = CKEditor5Field(verbose_name='متن')
    published = models.BooleanField(default=False, verbose_name='منتشر شود')
    publish_at = models.DateTimeField(default=timezone.now, verbose_name='تاریخ انتشار')
    created = models.DateTimeField(auto_now_add=True, verbose_name='ساخته شده')
    updated = models.DateTimeField(auto_now=True, verbose_name='بروزرسانی شده')

    objects = PostQuerySet.as_manager()

    class Meta:
        ordering = ('-publish_at', '-id')
        verbose_name = 'پست'
        verbose_name_plural = 'پست ها'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('blog:detail', args=[self.slug])

    @property
    def author_name(self):
        if self.author is None:
            return 'لوکی'
        return self.author.get_full_name() or self.author.username


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments', verbose_name='پست')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments', verbose_name='کاربر')
    text = models.TextField(max_length=2000, verbose_name='متن')
    approved = models.BooleanField(default=False, verbose_name='تایید شده')
    created = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ')

    class Meta:
        ordering = ('created',)
        verbose_name = 'دیدگاه'
        verbose_name_plural = 'دیدگاه ها'

    def __str__(self):
        return '{} - {}'.format(self.user, self.post)
