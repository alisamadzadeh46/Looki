import jdatetime
from django import template
from django.utils import timezone

register = template.Library()

PERSIAN_DIGITS = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
MONTHS = ('فروردین', 'اردیبهشت', 'خرداد', 'تیر', 'مرداد', 'شهریور',
          'مهر', 'آبان', 'آذر', 'دی', 'بهمن', 'اسفند')


@register.filter
def fa_num(value):
    return str(value).translate(PERSIAN_DIGITS)


@register.filter
def toman(value):
    if value in (None, ''):
        return ''
    return fa_num('{:,}'.format(int(value))) + ' تومان'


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
