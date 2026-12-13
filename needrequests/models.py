from django.db import models
from django.conf import settings


class NeedRequest(models.Model):

    STATUS_CHOICES = [
        ('OPEN', 'Open'),
        ('FULFILLED', 'Fulfilled'),
        ('CANCELLED', 'Cancelled'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='need_requests'
    )

    title = models.CharField(max_length=150)
    description = models.TextField()
    quantity = models.PositiveIntegerField(default=1)
    needed_until = models.DateField(null=True, blank=True)

    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='OPEN'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class NeedResponse(models.Model):
    need_request=models.ForeignKey(NeedRequest,on_delete=models.CASCADE,related_name='responses')
    responder=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='need_responses')
    message=models.TextField()
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"Response to{self.need_request.title}"

