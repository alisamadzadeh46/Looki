from django.urls import path

from . import views

app_name = 'product'

urlpatterns = [
    path('', views.Products.as_view(), name='show_product'),
    path('category/<str:slug>/', views.Products.as_view(), name='category'),
    path('product-details/<int:id>/', views.ProductsDetails.as_view(), name='product_details'),
    path('quick-view/<int:id>/', views.QuickView.as_view(), name='quick_view'),
    path('review/<int:id>/', views.AddReview.as_view(), name='review'),
    path('favorite/<int:id>/', views.ToggleFavorite.as_view(), name='favorite'),
    path('compare/<int:id>/', views.ToggleCompare.as_view(), name='compare'),
]
