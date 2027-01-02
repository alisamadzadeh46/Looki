from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views import View

from .forms import CommentForm
from .models import Category, Post, Tag


def sidebar():
    live = Q(posts__published=True, posts__publish_at__lte=timezone.now())
    return {
        'categories': Category.objects.annotate(total=Count('posts', filter=live)).filter(total__gt=0),
        'tags': Tag.objects.filter(live).distinct(),
        'recent_posts': Post.objects.published()[:4],
    }


class Home(View):
    paginate_by = 6

    def get(self, request):
        posts = Post.objects.published()
        q = request.GET.get('q', '').strip()
        category = request.GET.get('category', '')
        tag = request.GET.get('tag', '')
        if q:
            posts = posts.filter(Q(title__icontains=q) | Q(summary__icontains=q))
        if category:
            posts = posts.filter(category__slug=category)
        if tag:
            posts = posts.filter(tags__slug=tag)
        page = Paginator(posts, self.paginate_by).get_page(request.GET.get('page'))
        return render(request, 'blog/index.html', {
            'posts': page, 'q': q, 'active_category': category, 'active_tag': tag, **sidebar()})


class PostDetail(View):
    def show(self, request, post, form):
        return render(request, 'blog/detail.html', {
            'post': post,
            'post_tags': post.tags.all(),
            'comments': post.comments.filter(approved=True).select_related('user'),
            'form': form,
            **sidebar(),
        })

    def get(self, request, slug):
        return self.show(request, get_object_or_404(Post.objects.published(), slug=slug), CommentForm())

    def post(self, request, slug):
        post = get_object_or_404(Post.objects.published(), slug=slug)
        if not request.user.is_authenticated:
            return redirect_to_login(post.get_absolute_url())
        form = CommentForm(request.POST)
        if not form.is_valid():
            return self.show(request, post, form)
        comment = form.save(commit=False)
        comment.post = post
        comment.user = request.user
        comment.save()
        messages.success(request, 'دیدگاه شما ثبت شد و پس از تایید نمایش داده می‌شود')
        return redirect(post)
