import re

from django import forms

from . import zarinpal
from .models import Order

DIGITS = str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789')


def clean_mobile(value):
    value = re.sub(r'[\s-]', '', value.translate(DIGITS))
    value = re.sub(r'^(\+98|0098)', '0', value)
    if not re.fullmatch(r'09\d{9}', value):
        raise forms.ValidationError('شماره موبایل را به شکل 09123456789 وارد کنید')
    return value


def clean_postal(value):
    value = re.sub(r'[\s-]', '', value.translate(DIGITS))
    if not re.fullmatch(r'\d{10}', value):
        raise forms.ValidationError('کد پستی باید ۱۰ رقم باشد')
    return value


class CheckoutForm(forms.ModelForm):
    # طول شماره بعد از یکدست شدن بررسی می شود
    phone = forms.CharField(max_length=20, label='موبایل')
    postal_code = forms.CharField(max_length=20, label='کد پستی')
    total = forms.IntegerField(widget=forms.HiddenInput)

    class Meta:
        model = Order
        fields = ('full_name', 'phone', 'province', 'city', 'address', 'postal_code', 'note', 'payment_method')
        widgets = {
            'address': forms.TextInput(),
            'note': forms.Textarea(attrs={'rows': 4}),
            'payment_method': forms.RadioSelect,
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        methods = [item for item in Order.PAYMENT_METHODS if item[0] != Order.ONLINE or zarinpal.is_enabled()]
        self.fields['payment_method'].choices = methods
        self.fields['payment_method'].initial = methods[0][0]
        for name, field in self.fields.items():
            if field.required:
                field.error_messages['required'] = 'این قسمت را پر کنید'

    def clean_phone(self):
        return clean_mobile(self.cleaned_data['phone'])

    def clean_postal_code(self):
        return clean_postal(self.cleaned_data['postal_code'])
