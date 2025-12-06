from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = [
        ('CLIENT', 'Client'),
        ('DOCTOR', 'Doctor'),
    ]

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='CLIENT',
    )
    phone = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"{self.username} ({self.role})"


class AnimalCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name_plural = "Animal categories"

    def __str__(self):
        return self.name


class DoctorProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='doctor_profile'
    )
    category = models.ForeignKey(
        AnimalCategory,
        on_delete=models.SET_NULL,
        null=True,
        related_name='doctors'
    )
    bio = models.TextField(blank=True)

    profile_photo = models.ImageField(upload_to='doctors/photos/', blank=True, null=True)
    degree_document = models.FileField(upload_to='doctors/degree/', blank=True, null=True)
    license_document = models.FileField(upload_to='doctors/license/', blank=True, null=True)
    passport_document = models.FileField(upload_to='doctors/passport/', blank=True, null=True)

    is_approved = models.BooleanField(default=False)

    def __str__(self):
        return f"DoctorProfile: {self.user.username}"


class ClientProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='client_profile'
    )
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"ClientProfile: {self.user.username}"
