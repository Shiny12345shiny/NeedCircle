
from django.db.models import Q
from django.utils import timezone

from rest_framework.decorators import (
    api_view,
    permission_classes,
    parser_classes
)
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser

from .models import Dispute, Evidence, Appeal, DisputeHistory
from .serializer import (
    DisputeSerializer,
    EvidenceSerializer,
    AppealSerializer,
    DisputeHistorySerializer
)

from bookings.models import Booking
from condition.models import Condition


# --------------------------------
# DISPUTE LIST AND CREATE
# --------------------------------

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def dispute_list(request):

    if request.method == 'GET':

        disputes = Dispute.objects.filter(
            Q(raised_by=request.user) |
            Q(booking__item__owner=request.user)
        ).distinct()

        serializer = DisputeSerializer(disputes, many=True)
        return Response(serializer.data)

    booking_id = request.data.get('booking')

    try:
        booking = Booking.objects.get(id=booking_id)

    except Booking.DoesNotExist:
        return Response(
            {"error": "Booking not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if booking.borrower != request.user:
        return Response(
            {"error": "Only the borrower can raise a dispute"},
            status=status.HTTP_403_FORBIDDEN
        )

    if booking.status not in ['ACCEPTED', 'COMPLETED']:
        return Response(
            {"error": "Dispute can only be raised for accepted or completed bookings"},
            status=status.HTTP_400_BAD_REQUEST
        )

    serializer = DisputeSerializer(data=request.data)

    if serializer.is_valid():

        dispute = serializer.save(raised_by=request.user)

        DisputeHistory.objects.create(
            dispute=dispute,
            changed_by=request.user,
            old_status='',
            new_status=dispute.status,
            remarks='Dispute created'
        )

        return Response(
            DisputeSerializer(dispute).data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


# --------------------------------
# ADMIN DISPUTE MANAGEMENT
# --------------------------------

@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def dispute_admin(request):

    if not request.user.is_staff:
        return Response(
            {"error": "Only admin can manage disputes"},
            status=status.HTTP_403_FORBIDDEN
        )

    if request.method == 'GET':

        disputes = Dispute.objects.all()
        serializer = DisputeSerializer(disputes, many=True)

        return Response(serializer.data)

    dispute_id = request.data.get('dispute_id')

    try:
        dispute = Dispute.objects.get(id=dispute_id)

    except Dispute.DoesNotExist:
        return Response(
            {"error": "Dispute not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    new_status = request.data.get('status')
    remarks = request.data.get('admin_remarks')

    if new_status not in ['UNDER_REVIEW', 'RESOLVED', 'REJECTED']:
        return Response(
            {"error": "Invalid dispute status"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if dispute.status == new_status:
        return Response(
            {"error": "Dispute is already in this status"},
            status=status.HTTP_400_BAD_REQUEST
        )

    old_status = dispute.status

    dispute.status = new_status

    if remarks is not None:
        dispute.admin_remarks = remarks

    dispute.save()

    DisputeHistory.objects.create(
        dispute=dispute,
        changed_by=request.user,
        old_status=old_status,
        new_status=new_status,
        remarks=remarks or ''
    )

    return Response(DisputeSerializer(dispute).data)


# --------------------------------
# OWNER RESPONSE
# --------------------------------

@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def owner_response(request, dispute_id):

    try:
        dispute = Dispute.objects.get(id=dispute_id)

    except Dispute.DoesNotExist:
        return Response(
            {"error": "Dispute not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if dispute.booking.item.owner != request.user:
        return Response(
            {"error": "Only the item owner can respond"},
            status=status.HTTP_403_FORBIDDEN
        )

    response_text = request.data.get('owner_response')

    if not response_text:
        return Response(
            {"error": "Owner response is required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    dispute.owner_response = response_text
    dispute.owner_responded_at = timezone.now()
    dispute.save()

    return Response({
        "message": "Owner response submitted successfully",
        "owner_response": dispute.owner_response,
        "owner_responded_at": dispute.owner_responded_at
    })


# --------------------------------
# UPLOAD DISPUTE EVIDENCE
# --------------------------------

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def upload_evidence(request, dispute_id):

    try:
        dispute = Dispute.objects.get(id=dispute_id)

    except Dispute.DoesNotExist:
        return Response(
            {"error": "Dispute not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if (
        dispute.booking.borrower != request.user
        and dispute.booking.item.owner != request.user
    ):
        return Response(
            {"error": "Only the borrower or owner can upload evidence"},
            status=status.HTTP_403_FORBIDDEN
        )

    if dispute.status in ['RESOLVED', 'REJECTED']:
        return Response(
            {"error": "Cannot upload evidence after dispute is closed"},
            status=status.HTTP_400_BAD_REQUEST
        )

    serializer = EvidenceSerializer(data=request.data)

    if serializer.is_valid():

        evidence = serializer.save(
            dispute=dispute,
            condition=None,
            uploaded_by=request.user
        )

        return Response(
            EvidenceSerializer(evidence).data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


# --------------------------------
# UPLOAD CONDITION EVIDENCE
# --------------------------------

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def upload_condition_evidence(request, condition_id):

    try:
        condition = Condition.objects.select_related(
            'booking',
            'booking__item'
        ).get(id=condition_id)

    except Condition.DoesNotExist:
        return Response(
            {"error": "Condition not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    booking = condition.booking

    if condition.condition_type == 'BEFORE':
        allowed_user = booking.item.owner
    else:
        allowed_user = booking.borrower

    if request.user != allowed_user:
        return Response(
            {"error": "You are not allowed to upload this condition evidence"},
            status=status.HTTP_403_FORBIDDEN
        )

    serializer = EvidenceSerializer(data=request.data)

    if serializer.is_valid():

        evidence = serializer.save(
            condition=condition,
            dispute=None,
            uploaded_by=request.user
        )

        return Response(
            EvidenceSerializer(evidence).data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


# --------------------------------
# SUBMIT AND VIEW APPEAL
# --------------------------------

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def submit_appeal(request, dispute_id):

    try:
        dispute = Dispute.objects.get(id=dispute_id)

    except Dispute.DoesNotExist:
        return Response(
            {"error": "Dispute not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if (
        dispute.booking.borrower != request.user
        and dispute.booking.item.owner != request.user
        and not request.user.is_staff
    ):
        return Response(
            {"error": "You are not allowed to access this appeal"},
            status=status.HTTP_403_FORBIDDEN
        )

    if request.method == 'GET':

        try:
            appeal = Appeal.objects.get(dispute=dispute)

        except Appeal.DoesNotExist:
            return Response(
                {"error": "No appeal found"},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(AppealSerializer(appeal).data)

    if dispute.status not in ['RESOLVED', 'REJECTED']:
        return Response(
            {"error": "Appeal can only be submitted after final decision"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if Appeal.objects.filter(dispute=dispute).exists():
        return Response(
            {"error": "An appeal has already been submitted"},
            status=status.HTTP_400_BAD_REQUEST
        )

    serializer = AppealSerializer(data=request.data)

    if serializer.is_valid():

        appeal = serializer.save(
            dispute=dispute,
            submitted_by=request.user
        )

        return Response(
            AppealSerializer(appeal).data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


# --------------------------------
# ADMIN APPEAL REVIEW
# --------------------------------

@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def admin_appeal_review(request):

    if not request.user.is_staff:
        return Response(
            {"error": "Only admin can review appeals"},
            status=status.HTTP_403_FORBIDDEN
        )

    if request.method == 'GET':

        appeals = Appeal.objects.all()

        return Response(
            AppealSerializer(appeals, many=True).data
        )

    appeal_id = request.data.get('appeal_id')

    try:
        appeal = Appeal.objects.get(id=appeal_id)

    except Appeal.DoesNotExist:
        return Response(
            {"error": "Appeal not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    new_status = request.data.get('status')
    remarks = request.data.get('admin_remarks')

    if new_status not in ['APPROVED', 'REJECTED']:
        return Response(
            {"error": "Invalid appeal status"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if appeal.status != 'PENDING':
        return Response(
            {"error": "This appeal has already been reviewed"},
            status=status.HTTP_400_BAD_REQUEST
        )

    appeal.status = new_status
    appeal.admin_remarks = remarks or ''
    appeal.reviewed_by = request.user
    appeal.save()

    if new_status == 'APPROVED':

        old_status = appeal.dispute.status

        appeal.dispute.status = 'UNDER_REVIEW'
        appeal.dispute.save()

        DisputeHistory.objects.create(
            dispute=appeal.dispute,
            changed_by=request.user,
            old_status=old_status,
            new_status='UNDER_REVIEW',
            remarks='Dispute reopened after appeal approval'
        )

    return Response(AppealSerializer(appeal).data)


# --------------------------------
# DISPUTE HISTORY
# --------------------------------

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dispute_history(request, dispute_id):

    try:
        dispute = Dispute.objects.get(id=dispute_id)

    except Dispute.DoesNotExist:
        return Response(
            {"error": "Dispute not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if (
        dispute.booking.borrower != request.user
        and dispute.booking.item.owner != request.user
        and not request.user.is_staff
    ):
        return Response(
            {"error": "You are not allowed to view this history"},
            status=status.HTTP_403_FORBIDDEN
        )

    history = DisputeHistory.objects.filter(
        dispute=dispute
    ).order_by('created_at')

    return Response(
        DisputeHistorySerializer(history, many=True).data
    )
