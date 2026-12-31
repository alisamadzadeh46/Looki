from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Comment, Post


class BlogTests(TestCase):
    fixtures = ['demo.json']

    def setUp(self):
        Post.objects.update(publish_at=timezone.now() - timedelta(days=1))
        self.post = Post.objects.first()

    def titles(self, **params):
        return [post.title for post in self.client.get(reverse('blog:home'), params).context['posts']]

    def test_list_and_filters(self):
        self.assertEqual(len(self.titles()), 3)
        self.assertEqual(self.titles(category=self.post.category.slug, q=self.post.title), [self.post.title])
        self.assertIn(self.post.title, self.titles(tag=self.post.tags.first().slug))

    def test_drafts_and_scheduled_posts_are_hidden(self):
        for change in ({'published': False}, {'publish_at': timezone.now() + timedelta(days=1)}):
            Post.objects.filter(pk=self.post.pk).update(**change)
            self.assertNotIn(self.post.title, self.titles())
            self.assertEqual(self.client.get(self.post.get_absolute_url()).status_code, 404)

    def test_comment(self):
        url = self.post.get_absolute_url()
        self.assertEqual(self.client.post(url, {'text': 'سلام'}).status_code, 302)
        self.assertFalse(Comment.objects.exists())
        self.client.force_login(User.objects.create_user('ali'))
        self.assertRedirects(self.client.post(url, {'text': '<b>خوب</b>'}), url)
        self.assertNotContains(self.client.get(url), 'خوب&lt;')
        Comment.objects.update(approved=True)
        self.assertContains(self.client.get(url), '&lt;b&gt;خوب')
