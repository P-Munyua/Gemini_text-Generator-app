# users/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    
    # New authentication URLs
    path('login-options/', views.login_options, name='login_options'),
    path('sms-login/', views.sms_login, name='sms_login'),
    path('phone-verify/', views.phone_verify, name='phone_verify'),
    path('wechat-callback/', views.wechat_callback, name='wechat_callback'),
    
    # Subscription URLs
    path('subscription-plans/', views.subscription_plans, name='subscription_plans'),
    path('upgrade/<str:plan_name>/', views.upgrade_subscription, name='upgrade_subscription'),
]