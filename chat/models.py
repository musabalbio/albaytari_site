from django.db import models
from django.conf import settings
from consultations.models import Consultation


User = settings.AUTH_USER_MODEL


class Message(models.Model):
    MESSAGE_TYPES = [
        ('TEXT', 'Text'),
        ('IMAGE', 'Image'),
        ('VIDEO', 'Video'),
        ('AUDIO', 'Audio'),
    ]

    consultation = models.ForeignKey(
        Consultation,
        on_delete=models.CASCADE,
        related_name='messages',
    )
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='messages',
    )
    message_type = models.CharField(
        max_length=10,
        choices=MESSAGE_TYPES,
        default='TEXT',
    )
    text = models.TextField(blank=True)
    file = models.FileField(
        upload_to='chat/files/',
        blank=True,
        null=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Message #{self.id} ({self.message_type})"
