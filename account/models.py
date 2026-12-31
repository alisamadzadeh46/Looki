from django.contrib.auth.models import User
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='کاربر')
    phone = models.CharField(max_length=11, blank=True, verbose_name='موبایل')
    province = models.CharField(max_length=50, blank=True, verbose_name='استان')
    city = models.CharField(max_length=50, blank=True, verbose_name='شهر')
    address = models.CharField(max_length=500, blank=True, verbose_name='آدرس')
    postal_code = models.CharField(max_length=10, blank=True, verbose_name='کد پستی')

    class Meta:
        verbose_name = 'پروفایل'
        verbose_name_plural = 'پروفایل ها'

    def __str__(self):
        return self.user.username
