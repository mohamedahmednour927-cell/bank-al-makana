from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from accounts.forms import LoginForm

urlpatterns = [
    # رابط التسجيل
    path('register/', views.register, name='register'),
    # رابط الدخول الجاهز من Django
    # path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html', authentication_form=LoginForm), name='login'),
    # رابط الخروج
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    # الصفحة الرئيسية
    path('', views.dashboard, name='dashboard'),
        # رابط صفحة التحويل
    path('transfer/', views.transfer, name='transfer'),
        # رابط كشف الحساب
    path('history/', views.history, name='history'),
        # رابط الخدمات
    path('services/', views.services, name='services'),
        # رابط ضبط الرقم السري
    path('set-pin/', views.set_pin, name='set_pin'),
        # رابط الإيصال، pk هو رقم التحويلة
    path('receipt/<int:pk>/', views.receipt, name='receipt'),
]