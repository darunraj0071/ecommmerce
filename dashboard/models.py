from django.db import models
from django.conf import settings

class PlatformBroadcast(models.Model):
    """
    Administrative announcements and broadcast alerts displayed to users upon login.
    """
    AUDIENCE_CHOICES = [
        ('all', 'All Users (Buyers & Sellers)'),
        ('buyer', 'Buyers Only'),
        ('seller', 'Sellers Only'),
    ]
    MESSAGE_TYPE_CHOICES = [
        ('info', 'Platform Information (Blue)'),
        ('success', 'Offer & Promotion (Gold / Green)'),
        ('warning', 'Operational Notice (Yellow)'),
        ('danger', 'Urgent Announcement (Red)'),
    ]

    title = models.CharField(max_length=200)
    message = models.TextField()
    broadcast_type = models.CharField(max_length=20, choices=MESSAGE_TYPE_CHOICES, default='info')
    target_audience = models.CharField(max_length=20, choices=AUDIENCE_CHOICES, default='all')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Platform Broadcast'
        verbose_name_plural = 'Platform Broadcasts'

    def __str__(self):
        return f"[{self.broadcast_type.upper()}] {self.title}"
