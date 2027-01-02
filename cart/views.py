from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.views import View

from home.templatetags.looki_tags import fa_num
from order.models import Coupon
from order.services import summarize
from product.models import Product
from product.views import respond

from .cart import Cart


def read_quantity(request):
    try:
        return max(int(request.POST.get('quantity', 1)), 0)
    except ValueError:
        return 1


def cart_data(request, cart):
    return {
        'count': len(cart),
        'mini_cart': render_to_string('cart/includes/mini-cart.html', {'cart': cart}, request=request),
    }


class CartPage(View):
    def get(self, request):
        cart = Cart(request)
        return render(request, 'cart/cart.html', {'summary': summarize(cart, request.session)})


class AddToCart(View):
    def post(self, request, id):
        product = get_object_or_404(Product, pk=id)
        cart = Cart(request)
        before = cart.quantity_of(product)
        wanted = max(read_quantity(request), 1)
        added = cart.add(product, wanted) - before

        if not product.is_available:
            message, ok = 'این محصول در حال حاضر موجود نیست', False
        elif added < wanted:
            message, ok = 'بیشتر از {} عدد از این محصول نمی‌توانید سفارش دهید'.format(
                fa_num(product.max_quantity)), added > 0
        else:
            message, ok = 'محصول به سبد خرید اضافه شد', True
        return respond(request, message, ok=ok, **cart_data(request, cart))


class UpdateCart(View):
    def post(self, request, id):
        product = get_object_or_404(Product, pk=id)
        quantity = read_quantity(request)
        if Cart(request).set(product, quantity) < quantity:
            messages.warning(request, 'تعداد «{}» به اندازه موجودی تنظیم شد'.format(product.name))
        return redirect('cart:cart')


class RemoveFromCart(View):
    def post(self, request, id):
        cart = Cart(request)
        cart.remove(id)
        return respond(request, 'محصول از سبد خرید حذف شد', **cart_data(request, cart))


class ApplyCoupon(View):
    def post(self, request):
        request.session.pop('coupon', None)
        code = request.POST.get('code', '').strip()
        if not code:
            return redirect('cart:cart')
        coupon = Coupon.objects.filter(code__iexact=code).first()
        if coupon and coupon.is_valid():
            request.session['coupon'] = coupon.pk
            messages.success(request, 'کد تخفیف اعمال شد')
        else:
            messages.error(request, 'کد تخفیف نامعتبر است یا مهلت آن تمام شده')
        return redirect('cart:cart')
