from django.contrib import admin
from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from order.models import Order, OrderItem, Payment
from product.models import Product, Review

from .models import ContactModel, Newsletter, SiteSettings
from .templatetags.looki_tags import toman


class DemoPagesTests(TestCase):
    fixtures = ['demo.json']

    def test_public_pages(self):
        for name in ('home:home', 'home:about-us', 'home:compare', 'home:contact', 'product:show_product',
                     'cart:cart', 'blog:home', 'account:login', 'account:register', 'account:password_reset'):
            with self.subTest(name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_no_template_leftovers(self):
        for name in ('home:home', 'product:show_product', 'blog:home', 'home:about-us', 'home:contact'):
            html = self.client.get(reverse(name)).content.decode()
            for leftover in ('.html"', 'لورم', 'devitems', 'domain.com'):
                with self.subTest(name, leftover=leftover):
                    self.assertNotIn(leftover, html)

    def test_favorites_need_login(self):
        self.assertRedirects(self.client.get(reverse('home:favorite')),
                             reverse('account:login') + '?next=' + reverse('home:favorite'))

    def test_missing_page(self):
        self.assertEqual(self.client.get('/no-such-page').status_code, 404)


class AdminPagesTests(TestCase):
    fixtures = ['demo.json']

    def setUp(self):
        self.user = User.objects.create_superuser('manager', 'manager@example.com', 'a-long-pass-1')
        self.client.force_login(self.user)
        self.order = Order.objects.create(
            user=self.user, full_name='علی', phone='09120000000', province='تهران', city='تهران', address='خیابان',
            postal_code='1234567890', items_total=1000, total=1000)
        product = Product.objects.first()
        OrderItem.objects.create(order=self.order, product=product, name=product.name, price=1000, quantity=1)
        Payment.objects.create(order=self.order, authority='A1', amount=1000)
        Review.objects.create(product=product, user=self.user, rating=5, text='خوب')

    def test_every_admin_page_opens(self):
        for model, model_admin in admin.site._registry.items():
            base = 'admin:{}_{}_'.format(model._meta.app_label, model._meta.model_name)
            urls = [reverse(base + 'changelist')]
            item = model.objects.first()
            if item:
                urls.append(reverse(base + 'change', args=[item.pk]))
            for url in urls:
                with self.subTest(url):
                    self.assertEqual(self.client.get(url).status_code, 200)
            with self.subTest(base + 'add'):
                self.assertIn(self.client.get(reverse(base + 'add')).status_code, (200, 302, 403))


class FormsTests(TestCase):
    def test_contact(self):
        data = {'name': 'علی', 'email': 'a@example.com', 'subject': 'سوال', 'message': 'سلام'}
        self.assertRedirects(self.client.post(reverse('home:contact'), data), reverse('home:contact'))
        self.assertEqual(ContactModel.objects.get().subject, 'سوال')

    def test_contact_long_name_is_refused(self):
        data = {'name': 'ع' * 51, 'email': 'a@example.com', 'subject': 'سوال', 'message': 'سلام'}
        self.assertEqual(self.client.post(reverse('home:contact'), data).status_code, 200)
        self.assertFalse(ContactModel.objects.exists())

    def test_newsletter_ignores_duplicates_and_foreign_redirects(self):
        url = reverse('home:newsletter')
        for email in ('a@example.com', 'A@example.com'):
            response = self.client.post(url, {'email': email, 'next': 'https://evil.example/'})
            self.assertRedirects(response, reverse('home:home'))
        self.assertEqual(Newsletter.objects.count(), 1)


class SiteSettingsTests(TestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)

    def test_shipping(self):
        site = SiteSettings(shipping_cost=50000, free_shipping_from=500000)
        self.assertEqual(site.shipping_for(499999), 50000)
        self.assertEqual(site.shipping_for(500000), 0)

    def test_changes_show_up_immediately(self):
        self.client.get(reverse('home:contact'))
        SiteSettings.objects.create(phone='02112345678')
        self.assertContains(self.client.get(reverse('home:contact')), '02112345678')

    def test_toman(self):
        self.assertEqual(toman(1250000), '۱,۲۵۰,۰۰۰ تومان')
