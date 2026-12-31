from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from order.models import Coupon
from product.models import Product
from product.tests import AJAX, make_product


class CartTests(TestCase):
    def setUp(self):
        self.product = make_product('کرم', 100000, stock=3)

    def add(self, quantity=1, product=None):
        url = reverse('cart:add', args=[(product or self.product).pk])
        return self.client.post(url, {'quantity': quantity}, **AJAX).json()

    def test_add_is_limited_to_stock(self):
        self.assertEqual(self.add(2)['count'], 2)
        self.assertEqual(self.add(2)['count'], 3)
        self.assertFalse(self.add(1)['ok'])

    def test_unavailable_products_are_refused(self):
        for number, extra in enumerate(({'status': Product.UNAVAILABLE}, {'future': True}, {'stock': 0})):
            data = self.add(product=make_product('محصول {}'.format(number), **extra))
            self.assertFalse(data['ok'])
            self.assertEqual(data['count'], 0)

    def test_bad_quantity(self):
        self.assertEqual(self.add('abc')['count'], 1)
        self.assertEqual(self.add('-5')['count'], 2)

    def test_update_and_remove(self):
        self.add()
        self.client.post(reverse('cart:update', args=[self.product.pk]), {'quantity': 2})
        self.assertEqual(self.client.get(reverse('cart:cart')).context['summary']['total'], 200000)
        self.client.post(reverse('cart:remove', args=[self.product.pk]))
        self.assertContains(self.client.get(reverse('cart:cart')), 'سبد خرید شما خالی است')

    def test_price_always_comes_from_the_database(self):
        self.add()
        Product.objects.update(discount_price=70000)
        self.assertEqual(self.client.get(reverse('cart:cart')).context['summary']['total'], 70000)

    def test_deleted_product_disappears(self):
        self.add()
        self.product.delete()
        self.assertContains(self.client.get(reverse('cart:cart')), 'سبد خرید شما خالی است')

    def test_coupon(self):
        now = timezone.now()
        Coupon.objects.create(code='LOOKI', percent=20, max_amount=30000, valid_from=now - timedelta(days=1),
                              valid_to=now + timedelta(days=1))
        Coupon.objects.create(code='OLD', percent=20, valid_from=now - timedelta(days=2),
                              valid_to=now - timedelta(days=1))
        self.add(2)
        url = reverse('cart:coupon')
        self.client.post(url, {'code': 'looki'})
        summary = self.client.get(reverse('cart:cart')).context['summary']
        self.assertEqual((summary['discount'], summary['total']), (30000, 170000))
        self.client.post(url, {'code': 'old'})
        self.assertEqual(self.client.get(reverse('cart:cart')).context['summary']['discount'], 0)
