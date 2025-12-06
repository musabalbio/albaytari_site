from django.db import models
from django.conf import settings
from django.utils import timezone


User = settings.AUTH_USER_MODEL


class SubscriptionPlan(models.Model):
    PLAN_CHOICES = [
        ('SINGLE', 'Single Consultation'),
        ('MONTHLY', 'Monthly Plan'),
        ('YEARLY', 'Yearly Plan'),
    ]

    code = models.CharField(
        max_length=20,
        choices=PLAN_CHOICES,
        unique=True,
    )
    name = models.CharField(max_length=100)
    consultation_limit = models.PositiveIntegerField()
    duration_days = models.PositiveIntegerField(
        default=0,  # في المرحلة الأولى مش هنستخدم الوقت بجدية
        help_text="Number of days the plan is valid (0 = ignore for now).",
    )

    def __str__(self):
        return self.name


class Subscription(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='subscriptions',
    )
    plan = models.ForeignKey(
        SubscriptionPlan,
        on_delete=models.CASCADE,
        related_name='subscriptions',
    )
    remaining_consultations = models.PositiveIntegerField()
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user} - {self.plan} ({self.remaining_consultations} left)"
