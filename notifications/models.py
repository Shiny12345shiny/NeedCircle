from django.db import models
from django.conf import settings

class Notification(models.Model):

    NOTIFICATION_TYPES = [
        ('BOOKING', 'Booking'),
        ('ACCEPTED', 'Booking Accepted'),
        ('REJECTED', 'Booking Rejected'),
        ('RESPONSE', 'Need Request Response'),
        ('RETURN', 'Item Returned'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    message = models.TextField()

    notification_type = models.CharField(
        max_length=20,
        choices=NOTIFICATION_TYPES
    )

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.message