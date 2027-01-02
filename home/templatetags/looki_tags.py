import jdatetime
from django import template
from django.templatetags.static import static
from django.utils import timezone
from django.utils.html import format_html

register = template.Library()

PERSIAN_DIGITS = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
MONTHS = ('فروردین', 'اردیبهشت', 'خرداد', 'تیر', 'مرداد', 'شهریور',
          'مهر', 'آبان', 'آذر', 'دی', 'بهمن', 'اسفند')


@register.filter
def fa_num(value):
    return str(value).translate(PERSIAN_DIGITS)


@register.filter
def grouped(value):
    """عدد فارسی با جداکننده هزارگان"""
    if value in (None, ''):
        return ''
    return fa_num('{:,}'.format(int(value)).replace(',', '٬'))


@register.filter
def toman(value):
    return grouped(value) and grouped(value) + ' تومان'


@register.filter
def is_in(value, items):
    return value in items


@register.filter
def jalali(value, with_time=False):
    if not value:
        return ''
    if timezone.is_aware(value):
        value = timezone.localtime(value)
    date = jdatetime.datetime.fromgregorian(datetime=value)
    text = '{} {} {}'.format(date.day, MONTHS[date.month - 1], date.year)
    if with_time:
        text += ' ساعت {:%H:%M}'.format(value)
    return fa_num(text)


@register.simple_tag(takes_context=True)
def query_string(context, **kwargs):
    """همان آدرس فعلی با پارامترهای تغییر کرده؛ برای صفحه بندی کنار فیلترها"""
    params = context['request'].GET.copy()
    for key, value in kwargs.items():
        if value in (None, ''):
            params.pop(key, None)
        else:
            params[key] = value
    return '?' + params.urlencode()


@register.simple_tag
def icon(name, css=''):
    """یک آیکون از static/looki/img/icons.svg"""
    return format_html('<svg class="icon {}" aria-hidden="true"><use href="{}#{}"></use></svg>',
                       css, static('looki/img/icons.svg'), name)


@register.simple_tag
def pan(item, css=''):
    """کلاس و رنگ زمینه قطعه ای که عکس رویش می نشیند؛ داخل تگ باز نوشته می شود"""
    attrs = format_html('class="pan {} {}"', css, item.tone_class)
    if item.tone:
        attrs = format_html('{} style="--tone: {}"', attrs, item.tone)
    return attrs
