from django.db import models
from django.conf import settings
from accounts.models import AnimalCategory


User = settings.AUTH_USER_MODEL


class Consultation(models.Model):
    STATUS_CHOICES = [
        ('OPEN', 'Open'),
        ('CLOSED', 'Closed'),
    ]

    client = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='client_consultations',
    )
    doctor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='doctor_consultations',
    )
    category = models.ForeignKey(
        AnimalCategory,
        on_delete=models.SET_NULL,
        null=True,
        related_name='consultations',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='OPEN',
    )

    def __str__(self):
        return f"Consultation #{self.id} - {self.client} → {self.doctor}"
