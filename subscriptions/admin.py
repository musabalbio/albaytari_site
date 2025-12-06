from django.contrib import admin
from .models import SubscriptionPlan, Subscription


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'consultation_limit', 'duration_days')
    list_filter = ('code',)


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'plan', 'remaining_consultations', 'is_active', 'start_date', 'end_date')
    list_filter = ('plan', 'is_active')
