from cart.cart import Cart
from product.models import Favorite

from .models import Palette, SiteSettings

THEMES = ('light', 'dark')


def appearance(request, site):
    """رنگ بندی و حالت تیره ای که بازدیدکننده انتخاب کرده؛ مقدارها را theme.js در کوکی می گذارد"""
    palette = request.COOKIES.get('looki_palette')
    if not site.visitor_palette or palette not in Palette.values:
        palette = site.palette
    theme = request.COOKIES.get('looki_theme')
    return {
        'palette': palette,
        'theme': theme if theme in THEMES else '',
        'palettes': Palette.choices if site.visitor_palette else (),
    }


def shop(request):
    favorite_ids = set()
    if request.user.is_authenticated:
        favorite_ids = set(Favorite.objects.filter(user=request.user).values_list('product_id', flat=True))
    site = SiteSettings.load()
    return {
        'site': site,
        'appearance': appearance(request, site),
        'cart': Cart(request),
        'favorite_ids': favorite_ids,
        'compare_ids': request.session.get('compare', []),
    }
