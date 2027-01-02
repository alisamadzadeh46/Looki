from django.contrib import admin, messages

from .models import Coupon, Order, OrderItem, Payment
from .services import cancel_order
from .zarinpal import GatewayError


class ReadOnlyInline(admin.TabularInline):
    extra = 0
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False


class OrderItemInline(ReadOnlyInline):
    model = OrderItem
    fields = ('name', 'price', 'quantity')


class PaymentInline(ReadOnlyInline):
    model = Payment
    fields = ('authority', 'amount', 'status', 'ref_id', 'created')
    readonly_fields = ('created',)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'phone', 'total', 'payment_method', 'is_paid', 'status', 'created')
    list_filter = ('status', 'is_paid', 'payment_method', 'created')
    search_fields = ('id', 'full_name', 'phone', 'user__username')
    readonly_fields = ('user', 'payment_method', 'items_total', 'coupon', 'discount', 'shipping_cost', 'total',
                       'paid_at', 'created', 'updated')
    inlines = (OrderItemInline, PaymentInline)
    actions = ('cancel',)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def formfield_for_choice_field(self, db_field, request, **kwargs):
        # لغو باید موجودی را برگرداند، پس فقط از منوی عملیات انجام می شود
        if db_field.name == 'status':
            order_id = request.resolver_match.kwargs.get('object_id')
            current = Order.objects.filter(pk=order_id).values_list('status', flat=True).first()
            kwargs['choices'] = [item for item in Order.STATUS if item[0] != Order.CANCELED or current == item[0]]
            if current == Order.CANCELED:
                kwargs['choices'] = [item for item in Order.STATUS if item[0] == Order.CANCELED]
        return super().formfield_for_choice_field(db_field, request, **kwargs)

    @admin.action(description='لغو سفارش‌های پرداخت نشده انتخاب شده')
    def cancel(self, request, queryset):
        canceled = 0
        for order in queryset:
            try:
                canceled += bool(order.can_cancel and cancel_order(order))
            except GatewayError as error:
                self.message_user(request, '{}: {}'.format(order, error), messages.ERROR)
        self.message_user(request, '{} سفارش لغو شد'.format(canceled))


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ('code', 'percent', 'valid_from', 'valid_to', 'used', 'max_uses', 'active')
    list_filter = ('active',)
    search_fields = ('code',)
