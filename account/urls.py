from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

app_name = 'account'

urlpatterns = [
    path('', views.Dashboard.as_view(), name='dashboard'),
    path('login/', views.Login.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('register/', views.Register.as_view(), name='register'),
    path('orders/', views.Orders.as_view(), name='orders'),
    path('profile/', views.EditProfile.as_view(), name='profile'),
    path('password/', views.ChangePassword.as_view(), name='password'),
    path('reset/', views.PasswordReset.as_view(), name='password_reset'),
    path('reset/sent/', views.PasswordResetDone.as_view(), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', views.PasswordResetConfirm.as_view(), name='password_reset_confirm'),
]
