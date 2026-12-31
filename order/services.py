from django.db import transaction
from django.db.models import F
from django.utils import timezone

from home.models import SiteSettings
from product.models import Product

from . import zarinpal
from .models import Coupon, Order, OrderItem, Payment


class OrderError(Exception):
    """پیام این خطا به مشتری نشان داده می شود"""


def summarize(cart, session):
    items_total = cart.total
    coupon = Coupon.objects.filter(pk=session.get('coupon')).first()
    if coupon and not coupon.is_valid():
        coupon = None
    discount = coupon.discount_for(items_total) if coupon else 0
    shipping = SiteSettings.load().shipping_for(items_total - discount) if items_total else 0
    return {
        'items_total': items_total,
        'coupon': coupon,
        'discount': discount,
        'shipping': shipping,
        'total': items_total - discount + shipping,
    }


@transaction.atomic
def create_order(user, cart, session, data, expected_total):
    """سفارش را می سازد و موجودی را همان لحظه کم می کند تا یک کالا دو بار فروخته نشود"""
    quantities = {int(pk): quantity for pk, quantity in cart.data.items()}
    products = list(Product.objects.select_for_update().filter(pk__in=quantities).order_by('pk'))
    if not products:
        raise OrderError('سبد خرید شما خالی است')
    for product in products:
        if quantities[product.pk] > product.max_quantity:
            raise OrderError('موجودی «{}» کافی نیست. لطفا سبد خرید را بررسی کنید'.format(product.name))

    coupon_id = session.get('coupon')
    if coupon_id:
        # قفل می شود تا دو سفارش همزمان از سقف استفاده کد رد نشوند
        Coupon.objects.select_for_update().filter(pk=coupon_id).first()
    cart._items = None
    summary = summarize(cart, session)
    if summary['total'] != expected_total:
        raise OrderError('قیمت سبد خرید تغییر کرده است. لطفا مبلغ جدید را بررسی و دوباره ثبت کنید')

    needs_payment = data['payment_method'] == Order.ONLINE and summary['total'] > 0
    order = Order.objects.create(
        user=user,
        status=Order.PENDING if needs_payment else Order.PROCESSING,
        is_paid=summary['total'] == 0,
        items_total=summary['items_total'],
        coupon=summary['coupon'],
        discount=summary['discount'],
        shipping_cost=summary['shipping'],
        total=summary['total'],
        **data,
    )
    for product in products:
        quantity = quantities[product.pk]
        OrderItem.objects.create(order=order, product=product, name=product.name, price=product.final_price,
                                 quantity=quantity, from_stock=product.stock is not None)
        if product.stock is not None:
            Product.objects.filter(pk=product.pk).update(stock=F('stock') - quantity)
    return order


def settle_payment(payment_id):
    """نتیجه پرداخت را از درگاه می پرسد و سفارش را به روز می کند. خروجی: پرداخت موفق بود یا نه"""
    with transaction.atomic():
        payment = Payment.objects.get(pk=payment_id)
        order = Order.objects.select_for_update().get(pk=payment.order_id)
        payment.refresh_from_db()
        if payment.status != Payment.PENDING:
            return payment.status == Payment.PAID
        if not order.can_pay:
            # تا وقتی تایید نکنیم زرین پال پول را به مشتری برمی گرداند
            payment.status = Payment.FAILED
            payment.save()
            return False

        ref_id = zarinpal.verify_payment(payment)
        if ref_id is None:
            payment.status = Payment.FAILED
            payment.save()
            return False
        payment.status = Payment.PAID
        payment.ref_id = ref_id
        payment.save()
        order.is_paid = True
        order.paid_at = timezone.now()
        order.status = Order.PROCESSING
        order.save()
        return True


def restore_stock(order):
    for item in order.items.filter(from_stock=True, product__isnull=False):
        Product.objects.filter(pk=item.product_id, stock__isnull=False).update(stock=F('stock') + item.quantity)


def cancel_order(order):
    """سفارش پرداخت نشده را لغو می کند. اگر معلوم شود پول پرداخت شده، سفارش لغو نمی شود"""
    for payment in order.payments.filter(status=Payment.PENDING):
        if settle_payment(payment.pk):
            return False
    with transaction.atomic():
        order = Order.objects.select_for_update().get(pk=order.pk)
        if not order.can_cancel:
            return False
        order.status = Order.CANCELED
        order.save()
        restore_stock(order)
    return True
