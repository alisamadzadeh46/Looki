<div align="center">

# لوکی

**فروشگاه اینترنتی لوازم آرایشی و بهداشتی با جنگو؛ فارسی و راست‌چین**

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.1-092E20?logo=django&logoColor=white)
![CSS](https://img.shields.io/badge/CSS-no%20framework-2C2573)
![JavaScript](https://img.shields.io/badge/JavaScript-ES%20modules-F7DF1E?logo=javascript&logoColor=black)

[English](README.md) | **فارسی**

</div>

![صفحه اصلی](docs/screenshots/home.jpg)

<div dir="rtl">

لوکی همه‌ی مسیر یک فروشگاه اینترنتی را دارد: دیدن محصولات، سبد خرید، ثبت سفارش، پرداخت آنلاین، پیگیری سفارش و پنل مدیریت. طراحی آن اختصاصی است، از یک پالت آرایش باز الهام گرفته و سه رنگ‌بندی دارد. قیمت‌ها به تومان، عددها فارسی و تاریخ‌ها شمسی هستند.

## امکانات

**فروشگاه**
- دسته‌بندی تو در تو، برند، مشخصات محصول و گالری تصویر
- جستجو، فیلتر و مرتب‌سازی
- قیمت با تخفیف، کنترل موجودی و محصولات «به زودی»
- مشاهده‌ی سریع، علاقه‌مندی‌ها، مقایسه و محصولات مرتبط
- امتیاز و نظر کاربران که بعد از تایید مدیر نمایش داده می‌شود

**طراحی**
- سه رنگ‌بندی نیلی، یاقوتی و شکلاتی، هر کدام با حالت روشن و تیره
- رنگ پیش‌فرض را فروشگاه انتخاب می‌کند و هر بازدیدکننده می‌تواند رنگ و حالت را برای خودش عوض کند
- هر عکس روی زمینه‌ای به رنگ خودش می‌نشیند
- مناسب موبایل، تبلت و دسکتاپ
- بدون فریم‌ورک CSS و جاوااسکریپت؛ فونت‌ها هم از خود پروژه بارگذاری می‌شوند

**سفارش**
- سبد خرید بدون نیاز به ورود
- کد تخفیف، هزینه‌ی ارسال قابل تنظیم و سقف ارسال رایگان
- پرداخت در محل یا پرداخت آنلاین با [زرین‌پال](https://www.zarinpal.com/) (آزمایشی و واقعی)
- موجودی هنگام ثبت سفارش رزرو می‌شود و با لغو سفارش برمی‌گردد

**حساب کاربری**
- ثبت‌نام، ورود، تغییر رمز و بازیابی رمز با ایمیل
- پیشخوان با سفارش‌ها، علاقه‌مندی‌ها و آدرس ذخیره‌شده

**بلاگ و صفحه‌ها**
- دسته‌بندی، تگ، جستجو و دیدگاه با تایید مدیر
- فرم تماس، خبرنامه و صفحه‌ی درباره‌ی ما

**پنل مدیریت**
- محصولات، سفارش‌ها، کدهای تخفیف، نظرات، بلاگ، بنرها و پیام‌ها
- تنظیمات سایت: رنگ‌بندی، اطلاعات تماس، شبکه‌های اجتماعی و هزینه‌ی ارسال
- ویرایشگر متن CKEditor 5

## تصاویر

### رنگ‌بندی‌ها

</div>

![سه رنگ‌بندی در حالت روشن و تیره](docs/screenshots/palettes.jpg)

<div dir="rtl">

### صفحه‌ها

</div>

| فروشگاه | محصول |
| :---: | :---: |
| ![فروشگاه](docs/screenshots/shop.jpg) | ![محصول](docs/screenshots/product.jpg) |
| **سبد خرید** | **تکمیل خرید** |
| ![سبد خرید](docs/screenshots/cart.jpg) | ![تکمیل خرید](docs/screenshots/checkout.jpg) |
| **سفارش** | **مقایسه** |
| ![سفارش](docs/screenshots/order.jpg) | ![مقایسه](docs/screenshots/compare.jpg) |
| **حساب کاربری** | **بلاگ** |
| ![حساب کاربری](docs/screenshots/dashboard.jpg) | ![بلاگ](docs/screenshots/blog.jpg) |

<div dir="rtl">

### پنل مدیریت

</div>

![پنل مدیریت](docs/screenshots/admin.jpg)

<div dir="rtl">

### موبایل

</div>

<p align="center">
  <img src="docs/screenshots/mobile-home.jpg" width="30%" alt="صفحه اصلی در موبایل">
  <img src="docs/screenshots/mobile-shop.jpg" width="30%" alt="فروشگاه در موبایل">
  <img src="docs/screenshots/mobile-product.jpg" width="30%" alt="محصول در موبایل">
</p>

<div dir="rtl">

## راه‌اندازی

به پایتون ۳.۱۲ یا بالاتر نیاز دارید.

</div>

```bash
git clone https://github.com/alisamadzadeh46/Looki.git
cd Looki
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # Windows: copy .env.example .env
```

<div dir="rtl">

یک کلید امنیتی بسازید و در فایل <code dir="ltr">.env</code> جلوی `SECRET_KEY` بگذارید:

</div>

```bash
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
```

<div dir="rtl">

بعد دیتابیس را بسازید و سایت را اجرا کنید. دستور `loaddata` اختیاری است و محصولات و پست‌های نمونه را اضافه می‌کند:

</div>

```bash
python manage.py migrate
python manage.py loaddata demo
python manage.py createsuperuser
python manage.py runserver
```

<div dir="rtl">

سایت روی <http://127.0.0.1:8000> و پنل مدیریت روی <http://127.0.0.1:8000/admin> باز می‌شود.

## تنظیمات

همه‌ی تنظیمات از فایل <code dir="ltr">.env</code> خوانده می‌شود:

| نام | توضیح |
| --- | --- |
| `SECRET_KEY` | کلید امنیتی جنگو (اجباری) |
| `DEBUG` | روی سرور باید `False` باشد |
| `ALLOWED_HOSTS` | دامنه‌های سایت، جداشده با کاما |
| `CSRF_TRUSTED_ORIGINS` | آدرس کامل سایت، مثل `https://example.com` |
| `USE_HTTPS` | وقتی سایت پشت nginx و روی https است `True` شود |
| `ZARINPAL_MERCHANT_ID` | مرچنت کد زرین‌پال. اگر خالی باشد فقط پرداخت در محل فعال است |
| `ZARINPAL_SANDBOX` | برای درگاه آزمایشی `True` و برای پرداخت واقعی `False` |
| `ORDER_PAYMENT_TIMEOUT` | مهلت پرداخت سفارش آنلاین به دقیقه |
| <code dir="ltr">EMAIL_*</code> | سرور ایمیل برای بازیابی رمز. بدون آن، ایمیل‌ها در ترمینال چاپ می‌شوند |

## رنگ‌ها

رنگ پیش‌فرض را در پنل مدیریت، بخش تنظیمات سایت انتخاب کنید. انتخاب رنگ برای بازدیدکننده‌ها را هم می‌توانید همان‌جا خاموش کنید.

برای اضافه کردن رنگ‌بندی خودتان:

1. در فایل `static/looki/css/tokens.css` یک بلوک روشن و یک بلوک تیره را کپی کنید، اسمشان را عوض کنید و رنگ‌ها را تغییر دهید.
2. همان اسم را به کلاس `Palette` در فایل `home/models.py` اضافه کنید.
3. دستورهای `python manage.py makemigrations` و `python manage.py migrate` را اجرا کنید.

رنگ تازه در پنل مدیریت و در انتخاب رنگ سایت دیده می‌شود.

## تست

</div>

```bash
python manage.py test
```

<div dir="rtl">

## استقرار روی سرور

1. مقدار `DEBUG=False`، `ALLOWED_HOSTS` و بقیه‌ی تنظیمات را در <code dir="ltr">.env</code> بگذارید.
2. دستورهای `python manage.py migrate` و `python manage.py collectstatic` را اجرا کنید. فایل‌های استاتیک با WhiteNoise سرو می‌شوند.
3. برنامه (`Looki.wsgi`) را با یک سرور WSGI مثل gunicorn اجرا کنید و پوشه‌ی `media` را با nginx روی آدرس <code dir="ltr">/media/</code> سرو کنید.
4. دستور زیر را هر چند دقیقه با cron اجرا کنید تا سفارش‌های آنلاین پرداخت‌نشده لغو شوند و موجودی برگردد:

</div>

```bash
python manage.py cancel_unpaid_orders
```

<div dir="rtl">

## ساختار پروژه

| پوشه | کار |
| --- | --- |
| `Looki` | تنظیمات و آدرس‌های اصلی |
| `home` | صفحه‌ی اصلی، تماس، خبرنامه، تنظیمات سایت و رنگ‌بندی‌ها |
| `product` | محصولات، دسته‌ها، نظرات، علاقه‌مندی و مقایسه |
| `cart` | سبد خرید و کد تخفیف |
| `order` | ثبت سفارش و پرداخت زرین‌پال |
| `account` | ورود، ثبت‌نام و پنل کاربر |
| `blog` | پست‌ها و دیدگاه‌ها |
| `templates` | قالب‌های HTML |
| `static` | فایل‌های CSS، جاوااسکریپت، فونت و آیکون |

## سازنده

علی صمدزاده، [@alisamadzadeh46](https://github.com/alisamadzadeh46)

</div>
