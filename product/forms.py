from django import forms

from .models import Brand, Category, Review

SORTS = (
    ('newest', 'جدیدترین'),
    ('cheapest', 'ارزان ترین'),
    ('expensive', 'گران ترین'),
    ('popular', 'محبوب ترین'),
    ('name', 'نام محصول'),
)


class ProductFilterForm(forms.Form):
    q = forms.CharField(required=False, max_length=100)
    category = forms.ModelMultipleChoiceField(Category.objects.all(), required=False)
    brand = forms.ModelMultipleChoiceField(Brand.objects.all(), required=False)
    min_price = forms.IntegerField(required=False, min_value=0)
    max_price = forms.IntegerField(required=False, min_value=0)
    available = forms.BooleanField(required=False)
    sale = forms.BooleanField(required=False)
    sort = forms.ChoiceField(choices=SORTS, required=False)


class ReviewForm(forms.ModelForm):
    rating = forms.TypedChoiceField(choices=[(i, i) for i in range(1, 6)], coerce=int,
                                    error_messages={'required': 'لطفا امتیاز خود را انتخاب کنید'})

    class Meta:
        model = Review
        fields = ('rating', 'text')
        error_messages = {'text': {'required': 'لطفا متن نظر خود را بنویسید'}}
