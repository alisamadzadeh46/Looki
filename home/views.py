from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View

from blog.models import Post
from product.catalog import add_covers, category_tree
from product.models import Brand, Product

from .forms import ContactForm, NewsletterForm
from .models import Banner


class Home(View):
    palette_size = 6
    banner_count = 2
    category_count = 4
    row_size = 4
    post_count = 3

    def get(self, request):
        products = Product.objects.with_rating()
        tabs = [
            ('new', 'محصولات جدید', products.filter(new=True).order_by('-created', '-id')[:self.row_size]),
            ('selling', 'در حال فروش', products.filter(are_selling=True).order_by('-created', '-id')[:self.row_size]),
            ('future', 'محصولات آینده', products.filter(future=True).order_by('-created', '-id')[:self.row_size]),
        ]
        return render(request, 'home/index.html', {
            'palette': Product.objects.showcase(self.palette_size),
            'categories': add_covers(category_tree()[:self.category_count]),
            'tabs': [tab for tab in tabs if tab[2]],
            'banners': Banner.objects.filter(active=True)[:self.banner_count],
            'latest_products': products.filter(future=False).order_by('-created', '-id')[:self.row_size],
            'posts': Post.objects.published()[:self.post_count],
            'brands': Brand.objects.all(),
        })


class AboutUs(View):
    def get(self, request):
        return render(request, 'home/about-us.html', {
            'categories': add_covers(category_tree()[:4]),
            'photos': Product.objects.showcase(6)[-3:],
        })


class Compare(View):
    def get(self, request):
        ids = request.session.get('compare', [])
        products = list(Product.objects.with_rating().filter(id__in=ids).prefetch_related('features'))
        products.sort(key=lambda product: ids.index(product.id))

        titles = []
        for product in products:
            product.feature_map = {feature.title: feature.value for feature in product.features.all()}
            titles += [title for title in product.feature_map if title not in titles]
        rows = [(title, [product.feature_map.get(title, '-') for product in products]) for title in titles]
        return render(request, 'home/compare.html', {'products': products, 'rows': rows})


class Favorites(LoginRequiredMixin, View):
    def get(self, request):
        products = Product.objects.with_rating().filter(favorites__user=request.user).order_by('-favorites__created')
        return render(request, 'home/favorite.html', {'products': products})


class Contact(View):
    form_class = ContactForm
    template_name = 'home/contact.html'

    def get(self, request):
        return render(request, self.template_name, {'form': self.form_class()})

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'پیام شما با موفقیت ثبت شد')
            return redirect('home:contact')
        return render(request, self.template_name, {'form': form})


class NewsletterSignup(View):
    def post(self, request):
        form = NewsletterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'ایمیل شما در خبرنامه ثبت شد')
        else:
            messages.error(request, form.errors['email'][0])
        back = request.POST.get('next', '')
        if not url_has_allowed_host_and_scheme(back, allowed_hosts={request.get_host()}):
            back = 'home:home'
        return redirect(back)
