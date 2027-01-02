from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password

from order.forms import clean_mobile, clean_postal

from .models import Profile

INPUT = {'dir': 'ltr'}


class LoginForm(AuthenticationForm):
    username = forms.CharField(label='نام کاربری', error_messages={'required': 'لطفا نام کاربری خود را وارد کنید'},
                               widget=forms.TextInput(attrs={'dir': 'auto', 'autocomplete': 'username',
                                                             'placeholder': 'نام کاربری شما'}))
    password = forms.CharField(label='کلمه عبور', strip=False,
                               error_messages={'required': 'لطفا رمز عبور خود را وارد کنید'},
                               widget=forms.PasswordInput(attrs={**INPUT, 'autocomplete': 'current-password'}))
    remember = forms.BooleanField(required=False, label='مرا بخاطر بسپار')

    error_messages = {**AuthenticationForm.error_messages, 'invalid_login': 'نام کاربری یا رمز عبور درست نیست'}


class UserRegistrationForm(forms.ModelForm):
    email = forms.EmailField(label='ایمیل', error_messages={'required': 'لطفا ایمیل خود را وارد کنید'},
                             widget=forms.EmailInput(attrs={**INPUT, 'autocomplete': 'email'}))
    password = forms.CharField(label='کلمه عبور', strip=False,
                               error_messages={'required': 'لطفا رمز عبور خود را وارد کنید'},
                               widget=forms.PasswordInput(attrs={**INPUT, 'autocomplete': 'new-password'}))
    password2 = forms.CharField(label='تکرار کلمه عبور', strip=False,
                                error_messages={'required': 'لطفا رمز عبور را تکرار کنید'},
                                widget=forms.PasswordInput(attrs={**INPUT, 'autocomplete': 'new-password'}))

    class Meta:
        model = User
        fields = ('username', 'email')
        labels = {'username': 'نام کاربری'}
        help_texts = {'username': 'حروف، عدد و علامت‌های @ . + - _'}
        widgets = {'username': forms.TextInput(attrs={**INPUT, 'autocomplete': 'username'})}
        error_messages = {
            'username': {
                'required': 'لطفا نام کاربری خود را وارد کنید',
                'unique': 'این نام کاربری قبلا ثبت شده است',
            },
        }

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('این نام کاربری قبلا ثبت شده است')
        return username

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('این ایمیل قبلا ثبت شده است')
        return email

    def clean(self):
        cd = super().clean()
        password = cd.get('password')
        if password:
            user = User(username=cd.get('username', ''), email=cd.get('email', ''))
            try:
                validate_password(password, user)
            except forms.ValidationError as error:
                self.add_error('password', error)
            if cd.get('password2') and password != cd['password2']:
                self.add_error('password2', 'رمز عبور و تکرار آن یکسان نیست')
        return cd

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
            Profile.objects.create(user=user)
        return user


class UserForm(forms.ModelForm):
    email = forms.EmailField(label='ایمیل')

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('این ایمیل قبلا ثبت شده است')
        return email


class ProfileForm(forms.ModelForm):
    phone = forms.CharField(max_length=20, required=False, label='موبایل')
    postal_code = forms.CharField(max_length=20, required=False, label='کد پستی')

    class Meta:
        model = Profile
        fields = ('phone', 'province', 'city', 'address', 'postal_code')

    def clean_phone(self):
        return clean_mobile(self.cleaned_data['phone']) if self.cleaned_data['phone'] else ''

    def clean_postal_code(self):
        return clean_postal(self.cleaned_data['postal_code']) if self.cleaned_data['postal_code'] else ''
