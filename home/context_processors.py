from cart.cart import Cart
from product.models import Favorite

from .models import SiteSettings


def shop(request):
    favorite_ids = set()
    if request.user.is_authenticated:
        favorite_ids = set(Favorite.objects.filter(user=request.user).values_list('product_id', flat=True))
    return {
        'site': SiteSettings.load(),
        'cart': Cart(request),
        'favorite_ids': favorite_ids,
        'compare_ids': request.session.get('compare', []),
    }
