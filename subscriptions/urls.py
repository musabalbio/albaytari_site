from django.urls import path
from . import views

app_name = 'subscriptions'

urlpatterns = [
    # صفحة عرض الباقات
    path('plans/', views.subscription_plans, name='plans_list'),

    # تفعيل الاشتراك في باقة معيّنة (plan_id رقم الباقة)
    path('plans/subscribe/<int:plan_id>/', views.subscribe_to_plan, name='subscribe_to_plan'),
]
