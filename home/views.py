from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View

from blog.models import Post
from product.models import Brand, Product

from .forms import ContactForm, NewsletterForm
from .models import Slider


class Home(View):
    def get(self, request):
        sliders = list(Slider.objects.all())
        products = Product.objects.with_rating()
        tabs = [
            ('new', 'محصولات جدید', products.filter(new=True)[:10]),
            ('selling', 'در حال فروش', products.filter(are_selling=True)[:10]),
            ('future', 'محصولات آینده', products.filter(future=True)[:10]),
        ]
        return render(request, 'home/index.html', {
            'main_slider': [slider for slider in sliders if slider.main_slider],
            'second_slider': [slider for slider in sliders if slider.second_slider],
            'third_slider': [slider for slider in sliders if slider.third_slider],
            'tabs': [tab for tab in tabs if tab[2]],
            'latest_products': products.filter(future=False).order_by('-created')[:10],
            'posts': Post.objects.published()[:6],
            'brands': Brand.objects.exclude(logo=''),
        })


class AboutUs(View):
    def get(self, request):
        return render(request, 'home/about-us.html')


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
        products = Product.objects.filter(favorites__user=request.user).order_by('-favorites__created')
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
