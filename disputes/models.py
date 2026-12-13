from django.db import models
from django.conf import settings
from bookings.models import Booking
class Dispute(models.Model):
    STATUS_CHOICES=[('OPEN','open'),
    ('UNDER_REVIEW','Under Review'),
    ('RESOLVED','Resolved'),('REJECTED','Rejected'),
    ]
    booking=models.ForeignKey(Booking,
    on_delete=models.CASCADE,
    related_name='disputes')
    raised_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,
    related_name="raised_disputes")
    reason=models.CharField(max_length=100)
    description=models.TextField()
    status=models.CharField(max_length=20,
    choices=STATUS_CHOICES,
    default='OPEN')
    admin_remarks=models.TextField(blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    owner_response = models.TextField(blank=True)
    owner_responded_at = models.DateTimeField(null=True, blank=True)
    def __str__(self):
        return f"Dispute{self.id}-{self.status}"

class Evidence(models.Model):
    dispute = models.ForeignKey(
        Dispute,
        on_delete=models.CASCADE,
        related_name="evidence",
        null=True,
        blank=True
    )

    condition = models.ForeignKey(
        'condition.Condition',
        on_delete=models.CASCADE,
        related_name='evidence',
        null=True,
        blank=True
    )
    uploaded_by=models.ForeignKey(settings.AUTH_USER_MODEL,
    on_delete=models.CASCADE,
    related_name='uploaded_evidence')
    image=models.ImageField(upload_to='dispute_evidence/')
    description=models.TextField(blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"Evidence for Dispute{self.dispute.id}"



class Appeal(models.Model):
    STATUS_CHOICES=[
('PENDING','Pending'),
('APPROVED','Approved'),
('REJECTED','Rejected'),
    ]

    dispute=models.OneToOneField(Dispute,
        on_delete=models.CASCADE,
        related_name='appeal'
    )
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='submitted_appeals'
    )

    reason = models.TextField()

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    admin_remarks = models.TextField(blank=True)

    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_appeals'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Appeal for Dispute {self.dispute.id}"


class DisputeHistory(models.Model):

    dispute = models.ForeignKey(
        Dispute,
        on_delete=models.CASCADE,
        related_name='history'
    )

    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    old_status = models.CharField(max_length=20)

    new_status = models.CharField(max_length=20)

    remarks = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Dispute {self.dispute.id}: {self.old_status} to {self.new_status}"
