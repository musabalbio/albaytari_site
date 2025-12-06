"""
URL configuration for config project.
"""

from django.contrib import admin
from django.urls import path, include

from accounts import views as accounts_views  # 👈 مهم: نضيف هذا


urlpatterns = [
    # الصفحة الرئيسية (Home)
    path("", accounts_views.home, name="home"),

    # لوحة الإدارة
    path("admin/", admin.site.urls),

    # حسابات العملاء (تسجيل / دخول / خروج)
    path("accounts/", include("accounts.urls")),

    # الدردشة
    path("chat/", include("chat.urls")),

    # الاستشارات (اختيار الفئة / الطبيب / استشاراتي...)
    path("", include("consultations.urls")),

    # الباقات (الاشتراكات)
    path("", include("subscriptions.urls")),
]
