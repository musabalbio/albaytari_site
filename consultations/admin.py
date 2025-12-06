from django.contrib import admin
from .models import Consultation


@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):
    list_display = ('id', 'client', 'doctor', 'category', 'status', 'created_at')
    list_filter = ('status', 'category')
    search_fields = ('client__username', 'doctor__username')
