# لوکی | Looki

فروشگاه اینترنتی لوازم آرایشی و بهداشتی با جنگو. راست چین، فارسی و با تاریخ شمسی.

![صفحه اصلی لوکی](docs/home.jpg)

## امکانات

- **فروشگاه:** دسته بندی تو در تو، برند، مشخصات، گالری تصویر، تخفیف، موجودی انبار، جستجو، فیلتر و مرتب سازی
- **محصول:** مشاهده سریع، نظر و امتیاز (بعد از تایید مدیر)، علاقه مندی ها، مقایسه و محصولات مرتبط
- **خرید:** سبد خرید، کد تخفیف، هزینه ارسال، پرداخت در محل و پرداخت آنلاین با زرین پال
- **حساب کاربری:** ثبت نام، ورود، پیشخوان، سفارش ها، ویرایش اطلاعات، تغییر و بازیابی رمزعبور
- **بلاگ:** دسته بندی، تگ، جستجو و دیدگاه (بعد از تایید مدیر)
- **پنل مدیریت:** محصولات، سفارش ها، کدهای تخفیف، بلاگ، اسلایدر، پیام ها، خبرنامه و تنظیمات سایت

## اجرا روی سیستم خودتان

به پایتون ۳.۱۲ یا بالاتر نیاز دارید.

```bash
git clone https://github.com/alisamadzadeh46/Looki.git
cd Looki
python -m venv venv
source venv/bin/activate      # ویندوز: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env          # ویندوز: copy .env.example .env
```

یک کلید امنیتی بسازید و در فایل `.env` جلوی `SECRET_KEY` بگذارید:

```bash
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
```

بعد دیتابیس را بسازید و سایت را اجرا کنید:

```bash
python manage.py migrate
python manage.py loaddata demo      # اختیاری: محصولات و پست های نمونه
python manage.py createsuperuser
python manage.py runserver
```

سایت روی `http://127.0.0.1:8000` و پنل مدیریت روی `http://127.0.0.1:8000/admin/` باز می شود.

## تنظیمات

همه تنظیمات در فایل `.env` است:

| نام | توضیح |
| --- | --- |
| `SECRET_KEY` | کلید امنیتی جنگو (اجباری) |
| `DEBUG` | روی سرور باید `False` باشد |
| `ALLOWED_HOSTS` | دامنه های سایت، جدا شده با کاما |
| `CSRF_TRUSTED_ORIGINS` | آدرس کامل سایت، مثل `https://example.com` |
| `USE_HTTPS` | وقتی سایت پشت nginx و روی https است `True` شود |
| `ZARINPAL_MERCHANT_ID` | مرچنت کد زرین پال. اگر خالی باشد فقط پرداخت در محل فعال است |
| `ZARINPAL_SANDBOX` | `True` یعنی درگاه آزمایشی؛ برای پرداخت واقعی `False` شود |
| `ORDER_PAYMENT_TIMEOUT` | مهلت پرداخت سفارش آنلاین به دقیقه |
| `EMAIL_*` | سرور ایمیل برای بازیابی رمزعبور. بدون آن ایمیل ها در ترمینال چاپ می شوند |

هزینه ارسال، سقف ارسال رایگان، اطلاعات تماس و شبکه های اجتماعی از پنل مدیریت (تنظیمات سایت) عوض می شوند.

## تست

```bash
python manage.py test
```

## روی سرور

- `DEBUG=False` و `ALLOWED_HOSTS` را تنظیم کنید.
- `python manage.py migrate` و `python manage.py collectstatic` را اجرا کنید. فایل های استاتیک را خود برنامه سرو می کند.
- پوشه `media` را nginx باید روی آدرس `/media/` سرو کند.
- برنامه را با یک سرور WSGI مثل gunicorn اجرا کنید (`Looki.wsgi`).
- این دستور را هر چند دقیقه با cron اجرا کنید تا سفارش های پرداخت نشده لغو شوند و موجودی برگردد:

```bash
python manage.py cancel_unpaid_orders
```
