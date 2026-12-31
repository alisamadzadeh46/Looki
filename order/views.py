from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views import View

from account.models import Profile
from cart.cart import Cart

from . import zarinpal
from .forms import CheckoutForm
from .models import Order, Payment
from .services import OrderError, cancel_order, create_order, settle_payment, summarize


def start_payment(request, order):
    try:
        authority, url = zarinpal.request_payment(order, request.build_absolute_uri(reverse('order:verify')))
    except zarinpal.GatewayError as error:
        messages.error(request, str(error))
        return redirect(order)
    Payment.objects.create(order=order, amount=order.total, authority=authority)
    return redirect(url)


class Checkout(LoginRequiredMixin, View):
    template_name = 'order/checkout.html'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            self.cart = Cart(request)
            if not self.cart.items or self.cart.has_problem:
                if self.cart.has_problem:
                    messages.error(request, 'موجودی بعضی از کالاها کافی نیست. لطفا سبد خرید را اصلاح کنید')
                return redirect('cart:cart')
        return super().dispatch(request, *args, **kwargs)

    def show(self, request, form):
        summary = summarize(self.cart, request.session)
        return render(request, self.template_name, {'form': form, 'summary': summary})

    def get(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        return self.show(request, CheckoutForm(initial={
            'full_name': request.user.get_full_name(),
            'phone': profile.phone,
            'province': profile.province,
            'city': profile.city,
            'address': profile.address,
            'postal_code': profile.postal_code,
        }))

    def post(self, request):
        form = CheckoutForm(request.POST)
        if not form.is_valid():
            return self.show(request, form)
        data = dict(form.cleaned_data)
        expected_total = data.pop('total')
        try:
            order = create_order(request.user, self.cart, request.session, data, expected_total)
        except OrderError as error:
            messages.error(request, str(error))
            self.cart = Cart(request)
            if not self.cart.items or self.cart.has_problem:
                return redirect('cart:cart')
            return self.show(request, form)
        self.cart.clear()
        self.remember_address(request.user, data)
        if order.can_pay:
            return start_payment(request, order)
        messages.success(request, 'سفارش شما با موفقیت ثبت شد')
        return redirect(order)

    @staticmethod
    def remember_address(user, data):
        profile, _ = Profile.objects.get_or_create(user=user)
        for field in ('phone', 'province', 'city', 'address', 'postal_code'):
            if not getattr(profile, field):
                setattr(profile, field, data[field])
        profile.save()


class OrderDetail(LoginRequiredMixin, View):
    def get(self, request, id):
        order = get_object_or_404(Order, pk=id, user=request.user)
        return render(request, 'order/detail.html', {
            'order': order,
            'items': order.items.select_related('product'),
            'payment': order.payments.filter(status=Payment.PAID).first(),
            'online_enabled': zarinpal.is_enabled(),
            'panel': 'orders',
        })


class PayOrder(LoginRequiredMixin, View):
    def post(self, request, id):
        order = get_object_or_404(Order, pk=id, user=request.user)
        if not order.can_pay:
            messages.error(request, 'این سفارش قابل پرداخت نیست')
            return redirect(order)
        return start_payment(request, order)


class VerifyPayment(View):
    """زرین پال مشتری را بعد از پرداخت به این آدرس برمی گرداند"""

    def get(self, request):
        payment = get_object_or_404(Payment, authority=request.GET.get('Authority', ''))
        # به Status آدرس اعتماد نمی کنیم؛ نتیجه را از خود درگاه می پرسیم
        try:
            paid = settle_payment(payment.pk)
        except zarinpal.GatewayError:
            messages.warning(request, 'نتیجه پرداخت هنوز مشخص نیست. چند دقیقه دیگر وضعیت سفارش را ببینید')
        else:
            if paid:
                messages.success(request, 'پرداخت با موفقیت انجام شد')
            else:
                messages.error(request, 'پرداخت انجام نشد. اگر مبلغی کم شده باشد به حساب شما برمی گردد')
        return redirect(payment.order)


class CancelOrder(LoginRequiredMixin, View):
    def post(self, request, id):
        order = get_object_or_404(Order, pk=id, user=request.user)
        try:
            canceled = order.can_cancel and cancel_order(order)
        except zarinpal.GatewayError as error:
            messages.error(request, str(error))
            return redirect(order)
        if canceled:
            messages.success(request, 'سفارش لغو شد')
        else:
            messages.error(request, 'این سفارش دیگر قابل لغو نیست')
        return redirect(order)
