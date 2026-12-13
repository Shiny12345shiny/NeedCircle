from django.db import models
from django.conf import settings
from categories.models import Category


class Item(models.Model):

    CONDITION_CHOICES = [
        ('NEW', 'New'),
        ('GOOD', 'Good'),
        ('FAIR', 'Fair'),
    ]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='items'
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='items'
    )

    name = models.CharField(max_length=150)

    description = models.TextField()

    condition = models.CharField(
        max_length=10,
        choices=CONDITION_CHOICES,
        default='GOOD'
    )

    is_available = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
