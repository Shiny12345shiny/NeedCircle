from django.db import models
from bookings.models import Booking
class Condition(models.Model):
    CONDITION_CHOICES=[('NEW','New'),
    ('GOOD','Good'),
    ('FAIR','Fair'),
    ('DAMAGED','Damaged'),
    ]
    booking=models.ForeignKey(Booking,on_delete=models.CASCADE,related_name='conditions')
    condition_type=models.CharField(max_length=10,
    choices=[
        ('BEFORE','Before Borrowing'),
        ('AFTER','After Returning'),])

    condition=models.CharField(max_length=10,choices=CONDITION_CHOICES)
    description=models.TextField(blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['booking','condition_type'],name='unique_condition_per_booking_type')]
    def __str__(self):
        return f"{self.booking.id}-{self.condition_type}"