<div align="center">

# Looki

**An online cosmetics store built with Django, fully in Persian and right-to-left.**

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.1-092E20?logo=django&logoColor=white)
![CSS](https://img.shields.io/badge/CSS-no%20framework-2C2573)
![JavaScript](https://img.shields.io/badge/JavaScript-ES%20modules-F7DF1E?logo=javascript&logoColor=black)

**English** | [فارسی](README.fa.md)

</div>

![Home page](docs/screenshots/home.jpg)

Looki covers the whole path of an online shop: browsing products, cart, checkout, online payment, order tracking, and an admin panel to run it all. The design is its own, based on an open make-up palette, and comes in three color themes. Prices are in Toman, digits are Persian and dates use the Jalali calendar.

## Features

**Shop**
- Nested categories, brands, product specifications and image gallery
- Search, filters and sorting
- Discounted prices, stock control and "coming soon" products
- Quick view, favorites, side-by-side comparison and related products
- Ratings and reviews, shown after approval

**Design**
- Three color themes: indigo, ruby and cocoa, each with a light and a dark mode
- The store picks the default theme, and visitors can switch the theme and the mode for themselves
- Every photo sits on a background taken from its own color
- Made for mobile, tablet and desktop
- No CSS or JavaScript framework. The fonts are served from the project itself

**Orders**
- Session cart that works before login
- Coupons and configurable shipping cost with a free-shipping threshold
- Cash on delivery, or online payment with [Zarinpal](https://www.zarinpal.com/) (sandbox and live)
- Stock is reserved when the order is placed and released when it is canceled

**Accounts**
- Register, login, password change and password reset by email
- Dashboard with orders, favorites and saved address

**Blog and pages**
- Categories, tags, search and moderated comments
- Contact form, newsletter and about page

**Admin panel**
- Products, orders, coupons, reviews, blog, banners and messages
- Site settings: color theme, contact details, social links and shipping cost
- CKEditor 5 for rich text

## Screenshots

### Color themes

![Three color themes in light and dark](docs/screenshots/palettes.jpg)

### Pages

| Shop | Product |
| :---: | :---: |
| ![Shop](docs/screenshots/shop.jpg) | ![Product](docs/screenshots/product.jpg) |
| **Cart** | **Checkout** |
| ![Cart](docs/screenshots/cart.jpg) | ![Checkout](docs/screenshots/checkout.jpg) |
| **Order** | **Compare** |
| ![Order](docs/screenshots/order.jpg) | ![Compare](docs/screenshots/compare.jpg) |
| **Account** | **Blog** |
| ![Account](docs/screenshots/dashboard.jpg) | ![Blog](docs/screenshots/blog.jpg) |

### Admin panel

![Admin panel](docs/screenshots/admin.jpg)

### Mobile

<p align="center">
  <img src="docs/screenshots/mobile-home.jpg" width="30%" alt="Home page on mobile">
  <img src="docs/screenshots/mobile-shop.jpg" width="30%" alt="Shop on mobile">
  <img src="docs/screenshots/mobile-product.jpg" width="30%" alt="Product on mobile">
</p>

## Getting started

You need Python 3.12 or newer.

```bash
git clone https://github.com/alisamadzadeh46/Looki.git
cd Looki
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # Windows: copy .env.example .env
```

Generate a secret key and put it in `.env` as `SECRET_KEY`:

```bash
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
```

Create the database and start the site:

```bash
python manage.py migrate
python manage.py loaddata demo      # optional: sample products and posts
python manage.py createsuperuser
python manage.py runserver
```

The site is at <http://127.0.0.1:8000> and the admin panel at <http://127.0.0.1:8000/admin/>.

## Configuration

Everything is read from `.env`:

| Name | Description |
| --- | --- |
| `SECRET_KEY` | Django secret key (required) |
| `DEBUG` | Must be `False` on a server |
| `ALLOWED_HOSTS` | Domains of the site, separated by commas |
| `CSRF_TRUSTED_ORIGINS` | Full site address, such as `https://example.com` |
| `USE_HTTPS` | Set to `True` when the site is behind nginx on https |
| `ZARINPAL_MERCHANT_ID` | Zarinpal merchant ID. When empty, only cash on delivery is available |
| `ZARINPAL_SANDBOX` | `True` for the test gateway, `False` for real payments |
| `ORDER_PAYMENT_TIMEOUT` | Minutes a customer has to pay an online order |
| `EMAIL_*` | Mail server for password reset. Without it, emails are printed in the terminal |

## Colors

Choose the default theme in the admin panel, under site settings. The theme picker for visitors can be turned off in the same place.

To add a theme of your own:

1. Copy a light and a dark block in `static/looki/css/tokens.css`, rename them and change the colors.
2. Add the same name to `Palette` in `home/models.py`.
3. Run `python manage.py makemigrations` and `python manage.py migrate`.

The new theme then appears in the admin panel and in the theme picker.

## Tests

```bash
python manage.py test
```

## Deployment

1. Set `DEBUG=False`, `ALLOWED_HOSTS` and the other values in `.env`.
2. Run `python manage.py migrate` and `python manage.py collectstatic`. Static files are served by WhiteNoise.
3. Run `Looki.wsgi` with a WSGI server such as gunicorn, and let nginx serve the `media` folder at `/media/`.
4. Run this command every few minutes with cron. It cancels unpaid online orders and returns their stock:

```bash
python manage.py cancel_unpaid_orders
```

## Project structure

```text
Looki/       settings and main URLs
home/        home page, contact, newsletter, site settings, color themes
product/     products, categories, reviews, favorites, compare
cart/        shopping cart and coupons
order/       checkout, orders and Zarinpal payment
account/     login, registration and user panel
blog/        posts and comments
templates/   HTML templates
static/      CSS, JavaScript, fonts and icons
```

## Author

Ali Samadzadeh, [@alisamadzadeh46](https://github.com/alisamadzadeh46)
