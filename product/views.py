from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.db.models import Count, F, Max, Min, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View

from .catalog import category_tree, related_products
from .forms import SORTS, ProductFilterForm, ReviewForm
from .models import Brand, Category, Favorite, Product, Review


def is_ajax(request):
    return request.headers.get('X-Requested-With') == 'XMLHttpRequest'


def respond(request, message, ok=True, **data):
    """جواب مشترک دکمه های سبد، علاقه مندی و مقایسه؛ بدون جاوااسکریپت هم کار می کند"""
    if is_ajax(request):
        return JsonResponse({'ok': ok, 'message': message, **data})
    messages.add_message(request, messages.SUCCESS if ok else messages.ERROR, message)
    back = request.POST.get('next') or request.headers.get('Referer', '')
    if not url_has_allowed_host_and_scheme(back, allowed_hosts={request.get_host()},
                                           require_https=request.is_secure()):
        back = reverse('product:show_product')
    return redirect(back)


class Products(View):
    template_name = 'product/product.html'
    paginate_by = 12
    price_step = 1000
    ordering = {
        'newest': ('-created', '-id'),
        'cheapest': ('sale_price', '-id'),
        'expensive': ('-sale_price', '-id'),
        'popular': (F('rating').desc(nulls_last=True), '-review_count', '-id'),
        'name': ('name', 'id'),
    }

    def get(self, request, slug=None):
        category = get_object_or_404(Category, slug=slug) if slug else None
        form = ProductFilterForm(request.GET)
        form.is_valid()
        # فیلدهای نامعتبر در cleaned_data نیستند و نادیده گرفته می شوند
        cd = form.cleaned_data
        products = Product.objects.with_price().with_rating()

        if category:
            products = products.filter(category__in=category.family_ids())
        if cd.get('q'):
            products = products.filter(
                Q(name__icontains=cd['q']) | Q(summary__icontains=cd['q']) | Q(brand__name__icontains=cd['q'])
                | Q(category__name__icontains=cd['q']))
        price_range = Product.objects.with_price().aggregate(low=Min('sale_price'), high=Max('sale_price'))

        if cd.get('category'):
            ids = set().union(*(item.family_ids() for item in cd['category']))
            products = products.filter(category__in=ids)
        if cd.get('brand'):
            products = products.filter(brand__in=cd['brand'])
        if cd.get('min_price') is not None:
            products = products.filter(sale_price__gte=cd['min_price'])
        if cd.get('max_price') is not None:
            products = products.filter(sale_price__lte=cd['max_price'])
        if cd.get('available'):
            products = products.available()
        if cd.get('sale'):
            products = products.filter(discount_price__isnull=False)

        selected_categories = [item.pk for item in cd.get('category') or []]
        if category:
            selected_categories.append(category.pk)
        selected_brands = [item.pk for item in cd.get('brand') or []]

        sort = cd.get('sort') or 'newest'
        # محصول چند دسته ای نباید در نتیجه تکرار شود و میانگین امتیازش به هم بخورد
        products = Product.objects.with_price().with_rating().filter(
            pk__in=products.values('pk')).select_related('brand').order_by(*self.ordering[sort])
        page = Paginator(products, self.paginate_by).get_page(request.GET.get('page'))
        price = self.price_filter(price_range['low'] or 0, price_range['high'] or 0, cd)

        return render(request, self.template_name, {
            'products': page,
            'count': page.paginator.count,
            'category': category,
            'form': form,
            'q': cd.get('q', ''),
            'sort': sort,
            'sorts': SORTS,
            'sort_title': dict(SORTS)[sort],
            'selected_categories': selected_categories,
            'selected_brands': selected_brands,
            'filter_count': sum((len(selected_categories), len(selected_brands), bool(cd.get('available')),
                                 bool(cd.get('sale')), price['start'] > price['low'], price['end'] < price['high'])),
            'category_tree': category_tree(),
            'brands': Brand.objects.annotate(total=Count('products')).filter(total__gt=0),
            'price': price,
        })

    @classmethod
    def price_filter(cls, low, high, cd):
        """دو سر نوار قیمت؛ رو به بیرون گرد می شود تا ارزان ترین و گران ترین کالا هم داخلش باشند"""
        low = low // cls.price_step * cls.price_step
        high = -(-high // cls.price_step) * cls.price_step
        start, end = cd.get('min_price'), cd.get('max_price')
        return {
            'low': low, 'high': high, 'step': cls.price_step,
            'start': low if start is None else min(max(start, low), high),
            'end': high if end is None else min(max(end, low), high),
        }


class ProductsDetails(View):
    template_name = 'product/product-details.html'
    related_count = 4

    def get(self, request, id, review_form=None):
        product = get_object_or_404(Product.objects.with_rating().select_related('brand'), pk=id)
        user_review = None
        if request.user.is_authenticated:
            user_review = Review.objects.filter(product=product, user=request.user).first()
        return render(request, self.template_name, {
            'product': product,
            'images': product.images_set.all(),
            'features': product.features.all(),
            'categories': product.category.all(),
            'reviews': product.reviews.filter(approved=True).select_related('user'),
            'review_form': review_form or ReviewForm(),
            'user_review': user_review,
            'related': related_products(product, self.related_count),
        })


class QuickView(View):
    def get(self, request, id):
        product = get_object_or_404(Product.objects.with_rating(), pk=id)
        return render(request, 'product/includes/quick-view.html', {'product': product})


class AddReview(LoginRequiredMixin, View):
    def get(self, request, id):
        return redirect('product:product_details', id=id)

    def post(self, request, id):
        product = get_object_or_404(Product, pk=id)
        form = ReviewForm(request.POST)
        if not form.is_valid():
            return ProductsDetails().get(request, id, review_form=form)
        # نظر ویرایش شده دوباره باید تایید شود
        Review.objects.update_or_create(product=product, user=request.user,
                                        defaults={**form.cleaned_data, 'approved': False})
        messages.success(request, 'نظر شما ثبت شد و پس از تایید نمایش داده می‌شود')
        return redirect(product)


class ToggleFavorite(View):
    def post(self, request, id):
        product = get_object_or_404(Product, pk=id)
        if not request.user.is_authenticated:
            login_url = '{}?next={}'.format(reverse('account:login'), product.get_absolute_url())
            if is_ajax(request):
                return JsonResponse({'ok': False, 'login_url': login_url,
                                     'message': 'برای افزودن به علاقه‌مندی‌ها وارد شوید'})
            return redirect(login_url)
        favorite, created = Favorite.objects.get_or_create(user=request.user, product=product)
        if not created:
            favorite.delete()
        return respond(request, 'به علاقه‌مندی‌ها اضافه شد' if created else 'از علاقه‌مندی‌ها حذف شد',
                       active=created, count=request.user.favorites.count(), kind='favorite')


class ToggleCompare(View):
    limit = 4

    def post(self, request, id):
        product = get_object_or_404(Product, pk=id)
        ids = request.session.get('compare', [])
        active = product.pk not in ids
        if active and len(ids) >= self.limit:
            return respond(request, 'حداکثر ۴ محصول را می‌توانید با هم مقایسه کنید', ok=False,
                           active=False, count=len(ids), kind='compare')
        if active:
            ids = ids + [product.pk]
        else:
            ids = [pk for pk in ids if pk != product.pk]
        request.session['compare'] = ids
        return respond(request, 'به لیست مقایسه اضافه شد' if active else 'از لیست مقایسه حذف شد',
                       active=active, count=len(ids), kind='compare')
