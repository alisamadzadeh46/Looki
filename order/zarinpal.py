"""
https://www.zarinpal.com/docs/paymentGateway/
"""
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


class GatewayError(Exception):
    """درگاه در دسترس نیست یا درخواست را نپذیرفته؛ نتیجه پرداخت معلوم نیست"""


def is_enabled():
    return bool(settings.ZARINPAL_MERCHANT_ID)


def base_url():
    return 'https://{}.zarinpal.com/pg'.format('sandbox' if settings.ZARINPAL_SANDBOX else 'payment')


def call(action, **payload):
    payload['merchant_id'] = settings.ZARINPAL_MERCHANT_ID
    try:
        body = requests.post('{}/v4/payment/{}.json'.format(base_url(), action), json=payload, timeout=15).json()
    except (requests.RequestException, ValueError) as error:
        logger.warning('zarinpal %s failed: %s', action, error)
        raise GatewayError('ارتباط با درگاه پرداخت برقرار نشد. لطفا دوباره تلاش کنید') from error

    # درگاه برای بخش خالی به جای آبجکت، لیست خالی می فرستد
    data = body.get('data') or {}
    errors = body.get('errors') or {}
    code = data.get('code') if data else errors.get('code') if isinstance(errors, dict) else None
    return code, data


def request_payment(order, callback_url):
    """شناسه پرداخت و آدرس صفحه بانک را برمی گرداند"""
    code, data = call('request', amount=order.total, currency='IRT', callback_url=callback_url,
                      description='پرداخت سفارش {}'.format(order.pk),
                      metadata={'mobile': order.phone, 'order_id': str(order.pk)})
    if code != 100 or not data.get('authority'):
        logger.warning('zarinpal refused order %s with code %s', order.pk, code)
        raise GatewayError('درگاه پرداخت درخواست را نپذیرفت. لطفا بعدا تلاش کنید')
    return data['authority'], '{}/StartPay/{}'.format(base_url(), data['authority'])


def verify_payment(payment):
    """کد پیگیری پرداخت موفق، یا None اگر پولی پرداخت نشده باشد"""
    code, data = call('verify', amount=payment.amount, authority=payment.authority)
    if code in (100, 101):
        return str(data.get('ref_id', ''))
    # فقط این کدها یعنی پولی پرداخت نشده؛ بقیه خطای تنظیمات یا سرویس درگاه است
    if code in (-51, -54, -55):
        return None
    logger.warning('zarinpal verify of %s returned %s', payment.authority, code)
    raise GatewayError('درگاه پرداخت پاسخ مشخصی نداد')
