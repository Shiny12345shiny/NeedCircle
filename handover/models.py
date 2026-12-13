from django.db import models
from bookings.models import Booking
from django.conf import settings
class  Handover(models.Model):
    HANDOVER_CHOICES = [
    ('PENDING', 'Pending'),
    ('HANDED_OVER', 'Handed Over'),
    ('RETURN_REQUESTED', 'Return Requested'),
    ('RETURNED', 'Returned')
    ]
    booking=models.OneToOneField(Booking,on_delete=models.CASCADE,related_name="handover")
    owner=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='handover_owner')
    borrower = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='handover_borrower'
    )

    status = models.CharField(
        max_length=20,
        choices=HANDOVER_CHOICES,
        default='PENDING'
    )

    handed_over_at = models.DateTimeField(null=True, blank=True)
    returned_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Handover for Booking {self.booking.id}"
# Create your models here.
