from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    path('', views.CartPage.as_view(), name='cart'),
    path('add/<int:id>/', views.AddToCart.as_view(), name='add'),
    path('update/<int:id>/', views.UpdateCart.as_view(), name='update'),
    path('remove/<int:id>/', views.RemoveFromCart.as_view(), name='remove'),
    path('coupon/', views.ApplyCoupon.as_view(), name='coupon'),
]
