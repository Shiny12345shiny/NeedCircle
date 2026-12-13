
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .models import Condition
from .serializer import ConditionSerializer
from bookings.models import Booking


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def condition_list(request):

    # GET: Show conditions for bookings involving this user
    if request.method == 'GET':

        conditions = Condition.objects.filter(
            booking__borrower=request.user
        ) | Condition.objects.filter(
            booking__item__owner=request.user
        )

        serializer = ConditionSerializer(
            conditions.distinct(),
            many=True
        )

        return Response(serializer.data)

    # POST: Create a condition report
    booking_id = request.data.get('booking')

    try:
        booking = Booking.objects.get(id=booking_id)

    except Booking.DoesNotExist:
        return Response(
            {"error": "Booking not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    # Check whether user belongs to this booking
    if booking.borrower != request.user and booking.item.owner != request.user:
        return Response(
            {"error": "You are not allowed to add this condition"},
            status=status.HTTP_403_FORBIDDEN
        )

    # Check booking status
    if booking.status not in ['ACCEPTED', 'COMPLETED']:
        return Response(
            {"error": "Condition can only be added for accepted or completed bookings"},
            status=status.HTTP_400_BAD_REQUEST
        )

    condition_type = request.data.get('condition_type')

    # Check condition type
    if condition_type not in ['BEFORE', 'AFTER']:
        return Response(
            {"error": "Invalid condition type"},
            status=status.HTTP_400_BAD_REQUEST
        )

    # BEFORE: Only owner can submit
    if condition_type == 'BEFORE' and booking.item.owner != request.user:
        return Response(
            {"error": "Only the item owner can submit the BEFORE condition"},
            status=status.HTTP_403_FORBIDDEN
        )

    # AFTER: Only borrower can submit
    if condition_type == 'AFTER' and booking.borrower != request.user:
        return Response(
            {"error": "Only the borrower can submit the AFTER condition"},
            status=status.HTTP_403_FORBIDDEN
        )

    serializer = ConditionSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save(booking=booking)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )
