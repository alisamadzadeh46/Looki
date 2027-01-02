from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .catalog import add_covers, category_tree, related_products
from .models import Brand, Category, Favorite, Product, Review

AJAX = {'HTTP_X_REQUESTED_WITH': 'XMLHttpRequest'}


def make_product(name, price=100000, **kwargs):
    category = kwargs.pop('category', None)
    product = Product.objects.create(name=name, slug=name, price=price, image='products/demo/3.png',
                                     description='<p>متن</p>', **{'status': Product.AVAILABLE, **kwargs})
    if category:
        product.category.add(category)
    return product


class ProductListTests(TestCase):
    def setUp(self):
        self.parent = Category.objects.create(name='پوست', slug='پوست')
        self.child = Category.objects.create(name='کرم', slug='کرم', sub_category=self.parent)
        self.brand = Brand.objects.create(name='کالیستا', slug='کالیستا')
        self.cheap = make_product('ارزان', 50000, category=self.child, brand=self.brand)
        self.sale = make_product('حراج', 300000, discount_price=80000, category=self.parent)
        self.gone = make_product('تمام شده', 200000, stock=0, category=self.child)

    def names(self, url=None, **params):
        response = self.client.get(url or reverse('product:show_product'), params)
        self.assertEqual(response.status_code, 200)
        return [product.name for product in response.context['products']]

    def test_filters(self):
        self.assertEqual(self.names(q='حراج'), ['حراج'])
        self.assertEqual(self.names(q='کالیستا'), ['ارزان'])
        self.assertEqual(self.names(brand=self.brand.pk), ['ارزان'])
        self.assertEqual(self.names(sale='on'), ['حراج'])
        self.assertCountEqual(self.names(available='on'), ['ارزان', 'حراج'])
        self.assertCountEqual(self.names(category=self.parent.pk), ['ارزان', 'حراج', 'تمام شده'])

    def test_price_filter_and_sort_use_the_discounted_price(self):
        self.assertEqual(self.names(min_price=60000, max_price=100000), ['حراج'])
        self.assertEqual(self.names(sort='cheapest'), ['ارزان', 'حراج', 'تمام شده'])

    def test_bad_parameters_are_ignored(self):
        self.assertEqual(len(self.names(category='x', brand='9999', min_price='-5', sort='zzz', page='zzz')), 3)

    def test_category_page_includes_children(self):
        self.assertCountEqual(self.names(self.parent.get_absolute_url()), ['ارزان', 'حراج', 'تمام شده'])
        self.assertCountEqual(self.names(self.child.get_absolute_url()), ['ارزان', 'تمام شده'])

    def test_product_in_two_categories_is_listed_once(self):
        self.cheap.category.add(self.parent)
        for number, rating in enumerate((5, 5, 2)):
            Review.objects.create(product=self.cheap, user=User.objects.create(username=str(number)),
                                  rating=rating, text='.', approved=True)
        products = self.client.get(self.parent.get_absolute_url()).context['products']
        matches = [product for product in products if product == self.cheap]
        self.assertEqual(len(matches), 1)
        self.assertEqual((matches[0].rating, matches[0].review_count), (4, 3))

    def test_category_loop_is_refused(self):
        self.parent.sub_category = self.child
        with self.assertRaises(ValidationError):
            self.parent.full_clean()

    def test_category_tree_counts_each_product_once(self):
        self.cheap.category.add(self.parent)
        Category.objects.create(name='خالی', slug='خالی')
        tree = category_tree()
        self.assertEqual([(node.category, node.total) for node in tree], [(self.parent, 3)])
        self.assertEqual([(node.category, node.total) for node in tree[0].children], [(self.child, 2)])

    def test_category_cover_is_an_available_product(self):
        self.assertEqual(add_covers(category_tree())[0].cover, self.sale)

    def test_related_products_start_with_the_same_category(self):
        self.assertEqual(related_products(self.cheap, 4), [self.gone, self.sale])
        self.assertEqual(related_products(self.cheap, 1), [self.gone])

    def test_price_range_follows_the_products(self):
        price = self.client.get(reverse('product:show_product'), {'min_price': 60000}).context['price']
        self.assertEqual((price['low'], price['high'], price['start'], price['end']), (50000, 200000, 60000, 200000))

    def test_showcase_puts_chosen_products_first(self):
        self.cheap.palette_order = 1
        self.cheap.save()
        self.assertEqual(Product.objects.showcase(1)[0], self.cheap)


class ProductPageTests(TestCase):
    def setUp(self):
        self.product = make_product('کرم')
        self.user = User.objects.create_user('ali', 'ali@example.com', 'pass')

    def test_missing_product_is_404(self):
        self.assertEqual(self.client.get(reverse('product:product_details', args=[999])).status_code, 404)

    def test_quick_view(self):
        self.assertContains(self.client.get(reverse('product:quick_view', args=[self.product.pk])), 'کرم')

    def test_review_shows_after_approval(self):
        url = reverse('product:review', args=[self.product.pk])
        self.assertEqual(self.client.post(url, {'rating': 5, 'text': 'عالی بود'}).status_code, 302)
        self.assertFalse(Review.objects.exists())

        self.client.force_login(self.user)
        self.client.post(url, {'rating': 4, 'text': 'خوب بود'})
        self.client.post(url, {'rating': 5, 'text': 'عالی بود'})
        review = Review.objects.get()
        self.assertFalse(review.approved)
        self.assertNotContains(self.client.get(self.product.get_absolute_url()), 'عالی بود')
        Review.objects.update(approved=True)
        self.assertContains(self.client.get(self.product.get_absolute_url()), 'عالی بود')

    def test_invalid_review_keeps_the_text(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('product:review', args=[self.product.pk]), {'rating': 9, 'text': 'متن من'})
        self.assertContains(response, 'متن من')
        self.assertFalse(Review.objects.exists())

    def test_favorite(self):
        url = reverse('product:favorite', args=[self.product.pk])
        self.assertIn('login_url', self.client.post(url, **AJAX).json())
        self.client.force_login(self.user)
        self.assertTrue(self.client.post(url, **AJAX).json()['active'])
        self.assertContains(self.client.get(reverse('home:favorite')), 'کرم')
        self.assertFalse(self.client.post(url, **AJAX).json()['active'])
        self.assertFalse(Favorite.objects.exists())

    def test_compare_limit(self):
        for number in range(5):
            product = make_product('محصول {}'.format(number))
            data = self.client.post(reverse('product:compare', args=[product.pk]), **AJAX).json()
        self.assertFalse(data['ok'])
        self.assertEqual(data['count'], 4)
        self.assertContains(self.client.get(reverse('home:compare')), 'محصول 0')

    def test_state_changes_need_post(self):
        for name in ('product:favorite', 'product:compare', 'cart:add', 'cart:remove'):
            self.assertEqual(self.client.get(reverse(name, args=[self.product.pk])).status_code, 405)
