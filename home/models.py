from django.core.cache import cache
from django.db import models
from django.utils.html import format_html
from django_ckeditor_5.fields import CKEditor5Field

from .tones import TonedImage


class ContactModel(models.Model):
    name = models.CharField(max_length=50, verbose_name='نام ')
    email = models.EmailField(verbose_name='ایمیل ')
    subject = models.CharField(max_length=200, verbose_name='موضوع')
    message = models.TextField(verbose_name='متن پیام')
    is_read = models.BooleanField(default=False, verbose_name='خوانده شده')
    created = models.DateTimeField(auto_now_add=True, null=True, verbose_name='تاریخ ارسال')

    class Meta:
        ordering = ('-id',)
        verbose_name = 'پیام'
        verbose_name_plural = 'پیام ها'

    def __str__(self):
        return self.subject


class Banner(TonedImage):
    # متن بنر سمت راست عکس می نشیند
    tone_corners = ('top-right', 'bottom-right')

    title = models.CharField(max_length=50, verbose_name='عنوان')
    subtitle = models.CharField(max_length=100, blank=True, verbose_name='توضیح کوتاه')
    image = models.ImageField(upload_to='banners/', verbose_name='تصویر',
                              help_text='عکس افقی؛ سمت راست آن برای نوشته خالی باشد')
    link = models.CharField(max_length=300, blank=True, verbose_name='لینک',
                            help_text='اگر خالی باشد به صفحه فروشگاه می رود')
    active = models.BooleanField(default=True, verbose_name='نمایش در صفحه اصلی')
    order = models.PositiveSmallIntegerField(default=0, verbose_name='ترتیب نمایش')

    class Meta:
        ordering = ('order', 'id')
        verbose_name = 'بنر'
        verbose_name_plural = 'بنرها'

    def __str__(self):
        return self.title

    def image_tag(self):
        if self.image:
            return format_html('<img src="{}" height="50"/>', self.image.url)
        return ''

    image_tag.short_description = 'پیش نمایش'


class Newsletter(models.Model):
    email = models.EmailField(unique=True, verbose_name='ایمیل')
    created = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ عضویت')

    class Meta:
        ordering = ('-created',)
        verbose_name = 'عضو خبرنامه'
        verbose_name_plural = 'اعضای خبرنامه'

    def __str__(self):
        return self.email


class Palette(models.TextChoices):
    """رنگ بندی های سایت؛ مقدار هر کدام در static/looki/css/tokens.css تعریف شده است"""
    INDIGO = 'indigo', 'نیلی و گلبهی'
    RUBY = 'ruby', 'یاقوتی و صورتی'
    COCOA = 'cocoa', 'شکلاتی و هلویی'


class SiteSettings(models.Model):
    CACHE_KEY = 'site-settings'

    palette = models.CharField(max_length=20, choices=Palette.choices, default=Palette.INDIGO,
                               verbose_name='رنگ بندی سایت')
    visitor_palette = models.BooleanField(default=True, verbose_name='انتخاب رنگ توسط بازدیدکننده',
                                          help_text='هر بازدیدکننده می تواند رنگ سایت را برای خودش عوض کند')

    phone = models.CharField(max_length=30, blank=True, verbose_name='تلفن')
    email = models.EmailField(blank=True, verbose_name='ایمیل')
    address = models.CharField(max_length=300, blank=True, verbose_name='آدرس')
    map_url = models.URLField(max_length=1000, blank=True, verbose_name='لینک نقشه (embed)')
    short_about = models.CharField(max_length=300, blank=True, verbose_name='معرفی کوتاه در فوتر')
    about = CKEditor5Field(blank=True, verbose_name='متن صفحه درباره ما')
    instagram = models.URLField(blank=True, verbose_name='اینستاگرام')
    telegram = models.URLField(blank=True, verbose_name='تلگرام')
    twitter = models.URLField(blank=True, verbose_name='توییتر')
    facebook = models.URLField(blank=True, verbose_name='فیسبوک')
    youtube = models.URLField(blank=True, verbose_name='یوتیوب')
    shipping_cost = models.PositiveIntegerField(default=0, verbose_name='هزینه ارسال (تومان)')
    free_shipping_from = models.PositiveIntegerField(
        null=True, blank=True, verbose_name='ارسال رایگان از مبلغ (تومان)',
        help_text='اگر خالی باشد هزینه ارسال برای همه سفارش ها حساب می شود')

    class Meta:
        verbose_name = 'تنظیمات سایت'
        verbose_name_plural = 'تنظیمات سایت'

    def __str__(self):
        return 'تنظیمات سایت'

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)
        cache.delete(self.CACHE_KEY)

    @classmethod
    def load(cls):
        site = cache.get(cls.CACHE_KEY)
        if site is None:
            site = cls.objects.filter(pk=1).first() or cls(pk=1)
            cache.set(cls.CACHE_KEY, site, 60)
        return site

    def shipping_for(self, amount):
        if self.free_shipping_from is not None and amount >= self.free_shipping_from:
            return 0
        return self.shipping_cost

    @property
    def social_links(self):
        names = ('instagram', 'telegram', 'twitter', 'facebook', 'youtube')
        return [(name, self._meta.get_field(name).verbose_name, getattr(self, name))
                for name in names if getattr(self, name)]
