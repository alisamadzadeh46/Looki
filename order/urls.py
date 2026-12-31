from django.urls import path

from . import views

app_name = 'order'

urlpatterns = [
    path('checkout/', views.Checkout.as_view(), name='checkout'),
    path('verify/', views.VerifyPayment.as_view(), name='verify'),
    path('<int:id>/', views.OrderDetail.as_view(), name='detail'),
    path('<int:id>/pay/', views.PayOrder.as_view(), name='pay'),
    path('<int:id>/cancel/', views.CancelOrder.as_view(), name='cancel'),
]
