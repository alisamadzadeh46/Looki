from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from order.models import Order
from order.services import cancel_order
from order.zarinpal import GatewayError


class Command(BaseCommand):
    help = 'سفارش های آنلاینی را که به موقع پرداخت نشده اند لغو می کند و موجودی را برمی گرداند'

    def handle(self, *args, **options):
        deadline = timezone.now() - timedelta(minutes=settings.ORDER_PAYMENT_TIMEOUT)
        canceled = 0
        for order in Order.objects.filter(status=Order.PENDING, is_paid=False, created__lt=deadline):
            try:
                canceled += cancel_order(order)
            except GatewayError as error:
                self.stderr.write('سفارش {}: {}'.format(order.pk, error))
        self.stdout.write('{} سفارش لغو شد'.format(canceled))
