from django.db import models
from django .conf import settings
from items.models import Item
# Create your models here.
class Booking(models.Model):
    STATUS_CHOICES=[
         ('PENDING','Pending'),
         ('ACCEPTED','Accepted'),
         ('REJECTED','Rejected'),
         ('COMPLETED','Completed'),
         ('CANCELLED','Cancelled'),
    ]
    borrower=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='bookings')
    item=models.ForeignKey(Item,on_delete=models.CASCADE,related_name='bookings')
    start_date=models.DateField()
    end_date=models.DateField()
    status=models.CharField(max_length=15,choices=STATUS_CHOICES,default="PENDING")
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.borrower.username}-{self.item.name}"    