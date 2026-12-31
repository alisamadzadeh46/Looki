from django import forms

from .models import ContactModel, Newsletter


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactModel
        fields = ('name', 'email', 'subject', 'message')
        widgets = {'message': forms.Textarea(attrs={'class': 'pb-10'})}
        error_messages = {
            'name': {'required': 'لطفا نام خود را وارد کنید'},
            'email': {'required': 'لطفا ایمیل خود را وارد کنید'},
            'subject': {'required': 'لطفا موضوع پیام را وارد کنید'},
            'message': {'required': 'لطفا متن پیام خود را وارد کنید'},
        }


class NewsletterForm(forms.ModelForm):
    class Meta:
        model = Newsletter
        fields = ('email',)
        error_messages = {
            'email': {
                'required': 'لطفا ایمیل خود را وارد کنید',
                'unique': 'این ایمیل قبلا در خبرنامه ثبت شده است',
            },
        }

    def clean_email(self):
        return self.cleaned_data['email'].lower()
