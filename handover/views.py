from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import Handover
from .serializer import HandoverSerializer
from bookings.models import Booking
from django.utils import timezone
from notifications.models import Notification

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def handover_list(request):

    if request.method == 'GET':
        handovers = Handover.objects.filter(
            borrower=request.user
        ) | Handover.objects.filter(owner=request.user)

        serializer = HandoverSerializer(handovers, many=True)
        return Response(serializer.data)

    if request.method == 'POST':
        booking_id = request.data.get('booking_id')

        try:
            booking = Booking.objects.get(id=booking_id)
        except Booking.DoesNotExist:
            return Response(
                {"error": "Booking not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        if booking.borrower != request.user:
            return Response(
                {"error": "Only the borrower can create handover"},
                status=status.HTTP_403_FORBIDDEN
            )

        if booking.status != 'ACCEPTED':
            return Response(
                {"error": "Handover can only be created for accepted bookings"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if Handover.objects.filter(booking=booking).exists():
            return Response(
                {"error": "Handover already exists for this booking"},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = HandoverSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(
                booking=booking,
                borrower=booking.borrower,
                owner=booking.item.owner
            )
            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def confirm_handover(request, handover_id):

    try:
        handover = Handover.objects.get(id=handover_id)
    except Handover.DoesNotExist:
        return Response(
            {"error": "Handover not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if handover.owner != request.user:
        return Response(
            {"error": "Only the owner can confirm handover"},
            status=status.HTTP_403_FORBIDDEN
        )

    if handover.status != 'PENDING':
        return Response(
            {"error": "Handover already confirmed or completed"},
            status=status.HTTP_400_BAD_REQUEST
        )

    handover.status = 'HANDED_OVER'
    handover.handed_over_at = timezone.now()
    handover.save()
    serializer = HandoverSerializer(handover)
    return Response(serializer.data)

@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def confirm_return(request, handover_id):

    try:
        handover = Handover.objects.get(id=handover_id)
    except Handover.DoesNotExist:
        return Response(
            {"error": "Handover not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if handover.borrower != request.user:
        return Response(
            {"error": "Only the borrower can confirm return"},
            status=status.HTTP_403_FORBIDDEN
        )

    if handover.status != 'HANDED_OVER':
        return Response(
        {"error": "Item must be handed over before return"},
        status=status.HTTP_400_BAD_REQUEST
    )

    handover.status = 'RETURN_REQUESTED'
    handover.save()

  
    Notification.objects.create(
    user=handover.owner,
    message=f"{request.user.username} returned your item: {handover.booking.item.name}",
    notification_type='RETURN')

    serializer = HandoverSerializer(handover)
    return Response(serializer.data)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def confirm_return_received(request, handover_id):

    try:
        handover = Handover.objects.get(id=handover_id)
    except Handover.DoesNotExist:
        return Response(
            {"error": "Handover not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if handover.owner != request.user:
        return Response(
            {"error": "Only the owner can confirm receiving the item"},
            status=status.HTTP_403_FORBIDDEN
        )

    if handover.status != 'RETURN_REQUESTED':
        return Response(
            {"error": "Borrower has not requested return confirmation"},
            status=status.HTTP_400_BAD_REQUEST
        )

    handover.status = 'RETURNED'
    handover.returned_at = timezone.now()
    handover.save()

    booking = handover.booking
    booking.status = 'COMPLETED'
    booking.save()

    serializer = HandoverSerializer(handover)
    return Response(serializer.data)