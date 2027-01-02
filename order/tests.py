from datetime import timedelta
from io import StringIO
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from product.tests import make_product

from .models import Coupon, Order, Payment
from .zarinpal import GatewayError, verify_payment

ADDRESS = {'full_name': 'علی محمدی', 'phone': '۰۹۱۲۳۴۵۶۷۸۹', 'province': 'تهران', 'city': 'تهران',
           'address': 'خیابان آزادی', 'postal_code': '1234567890', 'note': ''}


@override_settings(ZARINPAL_MERCHANT_ID='test', ZARINPAL_SANDBOX=True)
class OrderTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('ali', 'ali@example.com', 'pass')
        self.client.force_login(self.user)
        self.product = make_product('کرم', 100000, stock=5)
        self.client.post(reverse('cart:add', args=[self.product.pk]), {'quantity': 2})

    def stock(self):
        self.product.refresh_from_db()
        return self.product.stock

    def checkout(self, method=Order.CASH, total=200000, **extra):
        return self.client.post(reverse('order:checkout'),
                                {**ADDRESS, 'payment_method': method, 'total': total, **extra})

    def start_online(self, authority='A1'):
        with patch('order.zarinpal.request_payment', return_value=(authority, 'https://bank.example/pay')):
            response = self.checkout(Order.ONLINE)
        self.assertRedirects(response, 'https://bank.example/pay', fetch_redirect_response=False)
        return Order.objects.get()

    def come_back(self, authority='A1', **verify):
        with patch('order.zarinpal.verify_payment', **verify) as gateway:
            self.client.get(reverse('order:verify'), {'Authority': authority, 'Status': 'OK'})
        return gateway

    def test_cash_order(self):
        response = self.checkout()
        order = Order.objects.get()
        self.assertRedirects(response, order.get_absolute_url())
        self.assertEqual((order.status, order.total, order.phone), (Order.PROCESSING, 200000, '09123456789'))
        self.assertEqual(self.stock(), 3)
        self.assertNotIn('coupon', self.client.session)
        self.assertEqual(self.client.session['cart'], {})
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.city, 'تهران')

    def test_checkout_needs_login_and_items(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse('order:checkout')).status_code, 302)
        self.client.force_login(self.user)
        self.assertRedirects(self.client.get(reverse('order:checkout')), reverse('cart:cart'))

    def test_invalid_address(self):
        response = self.checkout(phone='123', postal_code='12')
        self.assertEqual(set(response.context['form'].errors), {'phone', 'postal_code'})
        self.assertFalse(Order.objects.exists())

    def test_price_change_is_shown_before_ordering(self):
        self.product.price = 150000
        self.product.save()
        response = self.checkout()
        self.assertContains(response, 'قیمت سبد خرید تغییر کرده است')
        self.assertContains(response, 'خیابان آزادی')
        self.assertFalse(Order.objects.exists())

    def test_sold_out_during_checkout(self):
        self.product.stock = 1
        self.product.save()
        self.assertRedirects(self.checkout(), reverse('cart:cart'))
        self.assertFalse(Order.objects.exists())

    def test_coupon_use_limit(self):
        now = timezone.now()
        coupon = Coupon.objects.create(code='ONE', percent=50, max_uses=1, valid_from=now - timedelta(days=1),
                                       valid_to=now + timedelta(days=1))
        self.client.post(reverse('cart:coupon'), {'code': 'ONE'})
        self.checkout(total=100000)
        self.assertEqual(Order.objects.get().discount, 100000)
        self.assertFalse(coupon.is_valid())

    def test_successful_payment(self):
        order = self.start_online()
        self.assertEqual((order.status, self.stock()), (Order.PENDING, 3))
        self.come_back(return_value='12345')
        order.refresh_from_db()
        self.assertTrue(order.is_paid)
        self.assertEqual(order.status, Order.PROCESSING)
        self.assertContains(self.client.get(order.get_absolute_url()), '۱۲۳۴۵')
        self.come_back(return_value='12345').assert_not_called()

    def test_failed_payment_can_be_retried(self):
        order = self.start_online()
        self.come_back(return_value=None)
        order.refresh_from_db()
        self.assertTrue(order.can_pay)
        with patch('order.zarinpal.request_payment', return_value=('A2', 'https://bank.example/2')):
            self.client.post(reverse('order:pay', args=[order.pk]))
        self.come_back('A2', return_value='99')
        order.refresh_from_db()
        self.assertTrue(order.is_paid)

    def test_unknown_result_keeps_the_payment_open(self):
        order = self.start_online()
        self.come_back(side_effect=GatewayError('x'))
        order.refresh_from_db()
        self.assertEqual((order.status, order.payments.get().status), (Order.PENDING, Payment.PENDING))

    def test_gateway_down_keeps_the_order(self):
        with patch('order.zarinpal.request_payment', side_effect=GatewayError('قطع است')):
            response = self.checkout(Order.ONLINE)
        self.assertRedirects(response, Order.objects.get().get_absolute_url())

    def test_cancel_returns_stock_once(self):
        order = self.start_online()
        url = reverse('order:cancel', args=[order.pk])
        with patch('order.zarinpal.verify_payment', return_value=None):
            self.client.post(url)
            self.client.post(url)
        order.refresh_from_db()
        self.assertEqual((order.status, self.stock()), (Order.CANCELED, 5))
        # پرداختی که بعد از لغو برسد نباید تایید شود
        Payment.objects.update(status=Payment.PENDING)
        self.come_back(return_value='1').assert_not_called()
        order.refresh_from_db()
        self.assertFalse(order.is_paid)

    def test_expired_orders(self):
        order = self.start_online()
        call_command('cancel_unpaid_orders', verbosity=0, stdout=StringIO())
        self.assertEqual(self.stock(), 3)
        Order.objects.update(created=timezone.now() - timedelta(hours=1))
        with patch('order.zarinpal.verify_payment', return_value='77'):
            call_command('cancel_unpaid_orders', stdout=StringIO())
        order.refresh_from_db()
        self.assertTrue(order.is_paid)

        Order.objects.update(is_paid=False, status=Order.PENDING)
        call_command('cancel_unpaid_orders', stdout=StringIO())
        self.assertEqual(self.stock(), 5)

    def test_other_users_cannot_see_the_order(self):
        self.checkout()
        order = Order.objects.get()
        self.client.force_login(User.objects.create_user('reza', 'reza@example.com', 'pass'))
        self.assertEqual(self.client.get(order.get_absolute_url()).status_code, 404)
        self.assertEqual(self.client.post(reverse('order:cancel', args=[order.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('order:pay', args=[order.pk])).status_code, 404)

    @override_settings(ZARINPAL_MERCHANT_ID='')
    def test_online_payment_is_hidden_without_merchant(self):
        self.assertNotContains(self.client.get(reverse('order:checkout')), 'پرداخت آنلاین')
        self.assertIn('payment_method', self.checkout(Order.ONLINE).context['form'].errors)

    def test_gateway_answers(self):
        payment = Payment(amount=1000, authority='A')
        with patch('order.zarinpal.requests.post') as post:
            answer = post.return_value.json
            answer.return_value = {'data': {'code': 101, 'ref_id': 5}, 'errors': []}
            self.assertEqual(verify_payment(payment), '5')
            answer.return_value = {'data': [], 'errors': {'code': -51}}
            self.assertIsNone(verify_payment(payment))
            for body in ({'data': [], 'errors': {'code': -10}}, {'data': [], 'errors': []}):
                answer.return_value = body
                with self.assertRaises(GatewayError):
                    verify_payment(payment)

    def test_progress(self):
        def titles(**values):
            steps = Order(**values).progress
            return [step['title'] for step in steps if step['done']], [step['current'] for step in steps].count(True)

        self.assertEqual(titles(payment_method=Order.CASH, status=Order.PROCESSING),
                         (['ثبت سفارش', 'در حال آماده‌سازی'], 1))
        self.assertEqual(titles(payment_method=Order.ONLINE, status=Order.PENDING), (['در انتظار پرداخت'], 1))
        self.assertEqual(titles(payment_method=Order.ONLINE, status=Order.DELIVERED, is_paid=True)[0][0], 'پرداخت شده')
        self.assertEqual(Order(status=Order.CANCELED).progress, [])
