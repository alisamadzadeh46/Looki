from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone

from product.models import Product


class Coupon(models.Model):
    code = models.CharField(max_length=30, unique=True, verbose_name='کد')
    percent = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(100)],
                                               verbose_name='درصد تخفیف')
    max_amount = models.PositiveIntegerField(null=True, blank=True, verbose_name='سقف تخفیف (تومان)')
    valid_from = models.DateTimeField(verbose_name='شروع')
    valid_to = models.DateTimeField(verbose_name='پایان')
    max_uses = models.PositiveIntegerField(null=True, blank=True, verbose_name='تعداد دفعات مجاز',
                                           help_text='اگر خالی باشد محدودیتی ندارد')
    active = models.BooleanField(default=True, verbose_name='فعال')

    class Meta:
        ordering = ('-valid_to',)
        verbose_name = 'کد تخفیف'
        verbose_name_plural = 'کدهای تخفیف'

    def __str__(self):
        return self.code

    def used(self):
        return self.orders.exclude(status=Order.CANCELED).count()

    used.short_description = 'استفاده شده'

    def is_valid(self):
        if not self.active or not self.valid_from <= timezone.now() <= self.valid_to:
            return False
        return self.max_uses is None or self.used() < self.max_uses

    def discount_for(self, amount):
        discount = amount * self.percent // 100
        return discount if self.max_amount is None else min(discount, self.max_amount)


class Order(models.Model):
    ONLINE = 'online'
    CASH = 'cash'
    PAYMENT_METHODS = (
        (ONLINE, 'پرداخت آنلاین'),
        (CASH, 'پرداخت در محل'),
    )

    PENDING = 'pending'
    PROCESSING = 'processing'
    SENT = 'sent'
    DELIVERED = 'delivered'
    CANCELED = 'canceled'
    STATUS = (
        (PENDING, 'در انتظار پرداخت'),
        (PROCESSING, 'در حال آماده‌سازی'),
        (SENT, 'ارسال شده'),
        (DELIVERED, 'تحویل شده'),
        (CANCELED, 'لغو شده'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='orders',
                             verbose_name='کاربر')
    full_name = models.CharField(max_length=100, verbose_name='نام و نام خانوادگی')
    phone = models.CharField(max_length=11, verbose_name='موبایل')
    province = models.CharField(max_length=50, verbose_name='استان')
    city = models.CharField(max_length=50, verbose_name='شهر')
    address = models.CharField(max_length=500, verbose_name='آدرس')
    postal_code = models.CharField(max_length=10, verbose_name='کد پستی')
    note = models.TextField(max_length=1000, blank=True, verbose_name='توضیحات سفارش')

    payment_method = models.CharField(max_length=10, choices=PAYMENT_METHODS, verbose_name='روش پرداخت')
    status = models.CharField(max_length=20, choices=STATUS, default=PENDING, db_index=True, verbose_name='وضعیت')
    is_paid = models.BooleanField(default=False, verbose_name='پرداخت شده')
    paid_at = models.DateTimeField(null=True, blank=True, verbose_name='زمان پرداخت')

    items_total = models.PositiveBigIntegerField(verbose_name='جمع کالاها')
    coupon = models.ForeignKey(Coupon, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders',
                               verbose_name='کد تخفیف')
    discount = models.PositiveBigIntegerField(default=0, verbose_name='تخفیف')
    shipping_cost = models.PositiveIntegerField(default=0, verbose_name='هزینه ارسال')
    total = models.PositiveBigIntegerField(verbose_name='مبلغ قابل پرداخت')

    created = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')
    updated = models.DateTimeField(auto_now=True, verbose_name='آخرین تغییر')

    class Meta:
        ordering = ('-created', '-id')
        verbose_name = 'سفارش'
        verbose_name_plural = 'سفارش ها'

    def __str__(self):
        return 'سفارش {}'.format(self.pk)

    def get_absolute_url(self):
        return reverse('order:detail', args=[self.pk])

    @property
    def progress(self):
        """مرحله های سفارش برای نمایش به مشتری؛ سفارش لغو شده مرحله ای ندارد"""
        if self.status == self.CANCELED:
            return []
        titles = dict(self.STATUS)
        first = titles[self.PENDING]
        if self.payment_method == self.CASH:
            first = 'ثبت سفارش'
        elif self.is_paid:
            first = 'پرداخت شده'
        steps = (
            (self.PENDING, 'cash', first),
            (self.PROCESSING, 'box', titles[self.PROCESSING]),
            (self.SENT, 'truck', titles[self.SENT]),
            (self.DELIVERED, 'check', titles[self.DELIVERED]),
        )
        reached = [status for status, _, _ in steps].index(self.status)
        return [{'icon': icon, 'title': title, 'done': index <= reached, 'current': index == reached}
                for index, (_, icon, title) in enumerate(steps)]

    @property
    def can_pay(self):
        return self.payment_method == self.ONLINE and self.status == self.PENDING and not self.is_paid

    @property
    def can_cancel(self):
        return not self.is_paid and self.status in (self.PENDING, self.PROCESSING)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name='سفارش')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, related_name='order_items',
                                verbose_name='محصول')
    name = models.CharField(max_length=200, verbose_name='نام محصول')
    price = models.PositiveIntegerField(verbose_name='قیمت واحد')
    quantity = models.PositiveIntegerField(verbose_name='تعداد')
    # اگر موجودی محصول محدود نبوده، موقع لغو هم نباید چیزی به آن اضافه شود
    from_stock = models.BooleanField(default=False, editable=False)

    class Meta:
        verbose_name = 'کالا'
        verbose_name_plural = 'کالاها'

    def __str__(self):
        return self.name

    @property
    def total(self):
        return self.price * self.quantity


class Payment(models.Model):
    PENDING = 'pending'
    PAID = 'paid'
    FAILED = 'failed'
    STATUS = (
        (PENDING, 'در انتظار'),
        (PAID, 'موفق'),
        (FAILED, 'ناموفق'),
    )

    order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name='payments', verbose_name='سفارش')
    amount = models.PositiveBigIntegerField(verbose_name='مبلغ (تومان)')
    authority = models.CharField(max_length=100, unique=True, verbose_name='شناسه درگاه')
    status = models.CharField(max_length=10, choices=STATUS, default=PENDING, verbose_name='وضعیت')
    ref_id = models.CharField(max_length=50, blank=True, verbose_name='کد پیگیری')
    created = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ')

    class Meta:
        ordering = ('-created', '-id')
        verbose_name = 'پرداخت'
        verbose_name_plural = 'پرداخت ها'

    def __str__(self):
        return self.authority
