from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Avg, Count, Q
from django.db.models.functions import Coalesce
from django.urls import reverse
from django.utils.html import format_html
from django_ckeditor_5.fields import CKEditor5Field

from home.tones import TonedImage


class Category(TonedImage):
    sub_category = models.ForeignKey('self', on_delete=models.CASCADE, related_name='scategory', null=True, blank=True,
                                     verbose_name='دسته بندی والد')
    is_sub = models.BooleanField(default=False, editable=False, verbose_name='زیردسته بندی')
    name = models.CharField(max_length=200, blank=False, null=False, verbose_name='نام')
    slug = models.SlugField(max_length=200, unique=True, allow_unicode=True, verbose_name='اسلاگ')
    image = models.ImageField(upload_to='categories/', blank=True, verbose_name='تصویر',
                              help_text='برای صفحه اصلی؛ اگر خالی باشد عکس یکی از کالاهای دسته نمایش داده می شود')

    class Meta:
        ordering = ('name',)
        verbose_name = 'دسته بندی'
        verbose_name_plural = 'دسته بندی ها'

    def __str__(self):
        return self.name

    def clean(self):
        parent = self.sub_category
        while parent:
            if parent.pk == self.pk:
                raise ValidationError({'sub_category': 'یک دسته نمی‌تواند زیرمجموعه خودش باشد'})
            parent = parent.sub_category

    def save(self, *args, **kwargs):
        self.is_sub = self.sub_category_id is not None
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('product:category', args=[self.slug])

    def family_ids(self):
        """شناسه خود دسته و همه زیردسته هایش"""
        ids, level = {self.pk}, [self.pk]
        while level:
            level = [pk for pk in Category.objects.filter(sub_category__in=level).values_list('pk', flat=True)
                     if pk not in ids]
            ids.update(level)
        return ids


class Brand(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='نام')
    slug = models.SlugField(max_length=100, unique=True, allow_unicode=True, verbose_name='اسلاگ')
    logo = models.ImageField(upload_to='brands/', blank=True, verbose_name='لوگو')

    class Meta:
        ordering = ('name',)
        verbose_name = 'برند'
        verbose_name_plural = 'برندها'

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('product:show_product') + '?brand={}'.format(self.pk)


class ProductQuerySet(models.QuerySet):
    def with_price(self):
        return self.annotate(sale_price=Coalesce('discount_price', 'price'))

    def with_rating(self):
        approved = Q(reviews__approved=True)
        return self.annotate(rating=Avg('reviews__rating', filter=approved),
                             review_count=Count('reviews', filter=approved, distinct=True))

    def available(self):
        return self.filter(Q(stock__isnull=True) | Q(stock__gt=0), status=Product.AVAILABLE, future=False)

    def showcase(self, limit):
        """کالاهای پالت صفحه اصلی؛ تا وقتی مدیر چیزی انتخاب نکرده جدیدترین ها نمایش داده می شوند"""
        chosen = list(self.filter(palette_order__isnull=False).order_by('palette_order', '-id')[:limit])
        return chosen or list(self.filter(future=False).order_by('-created', '-id')[:limit])


class Product(TonedImage):
    AVAILABLE = 'موجود'
    UNAVAILABLE = 'ناموجود'
    STATUS = (
        (AVAILABLE, 'موجود'),
        (UNAVAILABLE, 'ناموجود')
    )
    MAX_PER_ORDER = 10

    category = models.ManyToManyField(Category, related_name='products', verbose_name='دسته بندی')
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, blank=True, related_name='products',
                              verbose_name='برند')
    name = models.CharField(max_length=200, verbose_name='نام', blank=False, null=False)
    slug = models.SlugField(max_length=200, unique=True, allow_unicode=True, verbose_name='اسلاگ')
    image = models.ImageField(upload_to='products/%Y/%m/%d/', verbose_name='تصویر')
    summary = models.CharField(max_length=300, blank=True, verbose_name='توضیح کوتاه')
    description = CKEditor5Field(verbose_name='توضیحات')
    price = models.PositiveIntegerField(verbose_name='قیمت (تومان)')
    discount_price = models.PositiveIntegerField(null=True, blank=True, verbose_name='قیمت با تخفیف (تومان)')
    status = models.CharField(choices=STATUS, max_length=120, verbose_name='وضعیت کالا')
    stock = models.PositiveIntegerField(null=True, blank=True, verbose_name='تعداد موجودی',
                                        help_text='اگر خالی باشد تعداد محدود نمی شود')
    created = models.DateTimeField(auto_now_add=True, verbose_name='ساخته شده')
    updated = models.DateTimeField(auto_now=True, verbose_name='بروزرسانی شده')
    new = models.BooleanField(default=False, verbose_name='افزودن به محصولات جدید')
    are_selling = models.BooleanField(default=False, verbose_name='درحال فروش')
    future = models.BooleanField(default=False, verbose_name='محصولات آینده')
    palette_order = models.PositiveSmallIntegerField(
        null=True, blank=True, verbose_name='جایگاه در پالت صفحه اصلی',
        help_text='از ۱ تا ۶؛ اگر خالی باشد این کالا در پالت نیست')

    objects = ProductQuerySet.as_manager()

    class Meta:
        ordering = ('name',)
        verbose_name = 'محصولات'
        verbose_name_plural = 'محصولات'

    def __str__(self):
        return self.name

    def clean(self):
        if self.discount_price is not None and self.price is not None and self.discount_price >= self.price:
            raise ValidationError({'discount_price': 'قیمت با تخفیف باید کمتر از قیمت اصلی باشد'})

    def get_absolute_url(self):
        return reverse('product:product_details', args=[self.pk])

    @property
    def final_price(self):
        return self.price if self.discount_price is None else self.discount_price

    @property
    def discount_percent(self):
        if self.discount_price is None or not self.price:
            return 0
        return round((self.price - self.discount_price) * 100 / self.price)

    @property
    def max_quantity(self):
        """بیشترین تعدادی که الان می شود سفارش داد"""
        if self.status != self.AVAILABLE or self.future:
            return 0
        if self.stock is None:
            return self.MAX_PER_ORDER
        return min(self.stock, self.MAX_PER_ORDER)

    @property
    def is_available(self):
        return self.max_quantity > 0

    def image_tag(self):
        if self.image:
            return format_html('<img src="{}" height="50"/>', self.image.url)
        return ''

    image_tag.short_description = 'پیش نمایش'


class ProductFeature(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='features', verbose_name='محصول')
    title = models.CharField(max_length=100, verbose_name='عنوان')
    value = models.CharField(max_length=300, verbose_name='مقدار')

    class Meta:
        ordering = ('id',)
        verbose_name = 'مشخصات'
        verbose_name_plural = 'مشخصات'

    def __str__(self):
        return self.title


class Images(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='محصول')
    title = models.CharField(max_length=50, blank=True, verbose_name='عنوان')
    image = models.ImageField(upload_to='image', verbose_name='تصویر')

    def __str__(self):
        return self.title or self.product.name

    class Meta:
        ordering = ('id',)
        verbose_name = 'تصاویر'
        verbose_name_plural = 'تصاویر'


class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews', verbose_name='محصول')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews', verbose_name='کاربر')
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)],
                                              verbose_name='امتیاز')
    text = models.TextField(max_length=2000, verbose_name='متن نظر')
    approved = models.BooleanField(default=False, verbose_name='تایید شده')
    created = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ')

    class Meta:
        ordering = ('-created',)
        verbose_name = 'نظر'
        verbose_name_plural = 'نظرات'
        constraints = [
            models.UniqueConstraint(fields=('product', 'user'), name='one_review_per_user'),
        ]

    def __str__(self):
        return '{} - {}'.format(self.user, self.product)


class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites', verbose_name='کاربر')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='favorites', verbose_name='محصول')
    created = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ')

    class Meta:
        verbose_name = 'علاقه مندی'
        verbose_name_plural = 'علاقه مندی ها'
        constraints = [
            models.UniqueConstraint(fields=('user', 'product'), name='one_favorite_per_user'),
        ]

    def __str__(self):
        return '{} - {}'.format(self.user, self.product)
