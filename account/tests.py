import re

from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase
from django.urls import reverse

from product.tests import make_product

PASSWORD = 'Sabz-Derakht-42'


class AccountTests(TestCase):
    def register(self, **extra):
        return self.client.post(reverse('account:register'), {
            'username': 'ali', 'email': 'ali@example.com', 'password': PASSWORD, 'password2': PASSWORD, **extra})

    def login(self, **extra):
        return self.client.post(reverse('account:login'), {'username': 'ali', 'password': PASSWORD, **extra})

    def test_register_and_login(self):
        self.assertRedirects(self.register(), reverse('account:login'))
        self.assertTrue(User.objects.get().profile)
        self.assertRedirects(self.login(), reverse('account:dashboard'))
        self.assertTrue(self.client.session.get_expire_at_browser_close())

    def test_remember_me(self):
        self.register()
        self.login(remember='on')
        self.assertFalse(self.client.session.get_expire_at_browser_close())

    def test_duplicate_and_weak_registrations(self):
        self.register()
        self.assertEqual(set(self.register(username='ALI').context['register_form'].errors), {'username', 'email'})
        self.assertIn('password', self.register(username='b', email='b@example.com', password='123',
                                                password2='123').context['register_form'].errors)
        self.assertIn('password2', self.register(username='b', email='b@example.com',
                                                 password2='x').context['register_form'].errors)
        self.assertEqual(User.objects.count(), 1)

    def test_login_next_stays_on_the_site(self):
        self.register()
        self.assertRedirects(self.login(next='https://evil.example/'), reverse('account:dashboard'))
        self.client.post(reverse('account:logout'))
        self.assertRedirects(self.login(next='/cart/'), '/cart/')

    def test_cart_survives_login(self):
        self.register()
        self.client.post(reverse('cart:add', args=[make_product('کرم').pk]))
        self.login()
        self.assertEqual(sum(self.client.session['cart'].values()), 1)

    def test_panel_pages(self):
        # کاربری که از خط فرمان ساخته شده پروفایل ندارد
        self.client.force_login(User.objects.create_superuser('admin', 'admin@example.com', PASSWORD))
        for name in ('dashboard', 'orders', 'profile', 'password'):
            self.assertEqual(self.client.get(reverse('account:' + name)).status_code, 200)
        self.client.logout()
        self.assertEqual(self.client.get(reverse('account:dashboard')).status_code, 302)

    def test_profile(self):
        self.register()
        self.login()
        data = {'first_name': 'علی', 'last_name': 'محمدی', 'email': 'new@example.com', 'phone': '+989123456789'}
        self.assertRedirects(self.client.post(reverse('account:profile'), data), reverse('account:profile'))
        user = User.objects.get()
        self.assertEqual((user.email, user.profile.phone), ('new@example.com', '09123456789'))

    def test_password_reset(self):
        self.register()
        self.client.post(reverse('account:password_reset'), {'email': 'ali@example.com'})
        path = re.search(r'http://testserver(\S+)', mail.outbox[0].body)[1]
        page = self.client.get(path, follow=True)
        new = 'Abi-Asman-73'
        self.client.post(page.request['PATH_INFO'], {'new_password1': new, 'new_password2': new})
        self.assertRedirects(self.login(password=new), reverse('account:dashboard'))


class AdminTests(TestCase):
    fixtures = ['demo.json']

    def test_admin_pages(self):
        self.client.force_login(User.objects.create_superuser('admin', 'admin@example.com', PASSWORD))
        for app, model in (('home', 'slider'), ('home', 'sitesettings'), ('home', 'contactmodel'),
                           ('product', 'product'), ('product', 'category'), ('product', 'brand'),
                           ('product', 'review'), ('order', 'order'), ('order', 'coupon'), ('blog', 'post'),
                           ('blog', 'comment'), ('account', 'profile')):
            with self.subTest(model):
                self.assertEqual(self.client.get(reverse('admin:{}_{}_changelist'.format(app, model))).status_code, 200)
        self.assertEqual(self.client.get(reverse('admin:product_product_change', args=[1])).status_code, 200)
        self.assertEqual(self.client.get(reverse('admin:blog_post_add')).status_code, 200)
