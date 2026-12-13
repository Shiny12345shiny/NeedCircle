
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import Booking
from .serializers import BookingSerializer
from items.models import Item
from django.utils import timezone
from notifications.models import Notification


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def booking_list(request):

    # GET - View bookings
    if request.method == 'GET':

        bookings = Booking.objects.filter(
            borrower=request.user
        ) | Booking.objects.filter(
            item__owner=request.user
        )

        serializer = BookingSerializer(
            bookings,
            many=True,
            context={'request': request}
        )

        return Response(serializer.data)

    # POST - Create booking request
    elif request.method == 'POST':

        item_id = request.data.get('item')

        try:
            item = Item.objects.get(id=item_id)
        except Item.DoesNotExist:
            return Response(
                {"error": "Item not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        # Prevent booking own item
        if item.owner == request.user:
            return Response(
                {"error": "You cannot book your own item"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check item availability
        if not item.is_available:
            return Response(
                {"error": "This item is not available"},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = BookingSerializer(data=request.data)

        start_date = request.data.get('start_date')
        end_date = request.data.get('end_date')

        if Booking.objects.filter(
            borrower=request.user,
            item=item,
            start_date=start_date,
            status__in=['PENDING', 'ACCEPTED']
        ).exists():
            return Response(
                {"error": "You have already requested this booking"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if serializer.is_valid():

            if serializer.validated_data['start_date'] >= serializer.validated_data['end_date']:
                return Response(
                    {"error": "End date must be after start date"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            booking = serializer.save(borrower=request.user)

            Notification.objects.create(
                user=item.owner,
                message=f"{request.user.username} requested to book your item: {item.name}",
                notification_type='BOOKING'
            )

            return Response(
                BookingSerializer(
                    booking,
                    context={'request': request}
                ).data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def booking_response(request, id):

    try:
        booking = Booking.objects.get(id=id)
    except Booking.DoesNotExist:
        return Response(
            {"error": "Booking not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if booking.item.owner != request.user:
        return Response(
            {"error": "Only the item owner can respond to this booking"},
            status=status.HTTP_403_FORBIDDEN
        )

    if booking.status != 'PENDING':
        return Response(
            {"error": "This booking has already been processed"},
            status=status.HTTP_400_BAD_REQUEST
        )

    new_status = request.data.get('status')

    if new_status not in ['ACCEPTED', 'REJECTED']:
        return Response(
            {"error": "Status must be ACCEPTED or REJECTED"},
            status=status.HTTP_400_BAD_REQUEST
        )

    booking.status = new_status
    booking.save()

    Notification.objects.create(
        user=booking.borrower,
        message=f"Your booking for {booking.item.name} was {new_status.lower()}.",
        notification_type=new_status
    )

    serializer = BookingSerializer(
        booking,
        context={'request': request}
    )

    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def booking_cancel(request, id):

    try:
        booking = Booking.objects.get(id=id)
    except Booking.DoesNotExist:
        return Response(
            {"error": "Booking not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if booking.borrower != request.user:
        return Response(
            {"error": "Only the borrower can cancel this booking"},
            status=status.HTTP_403_FORBIDDEN
        )

    if booking.status not in ['PENDING', 'ACCEPTED']:
        return Response(
            {"error": "This booking cannot be cancelled"},
            status=status.HTTP_400_BAD_REQUEST
        )

    booking.status = 'CANCELLED'
    booking.save()

    Notification.objects.create(
        user=booking.item.owner,
        message=f"{request.user.username} cancelled the booking for {booking.item.name}.",
        notification_type='BOOKING'
    )

    serializer = BookingSerializer(
        booking,
        context={'request': request}
    )

    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def booking_complete(request, id):

    try:
        booking = Booking.objects.get(id=id)
    except Booking.DoesNotExist:
        return Response(
            {"error": "Booking not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    # Only item owner can complete booking
    if booking.item.owner != request.user:
        return Response(
            {"error": "Only the item owner can complete this booking"},
            status=status.HTTP_403_FORBIDDEN
        )

    # Only accepted bookings can be completed
    if booking.status != 'ACCEPTED':
        return Response(
            {"error": "Only accepted bookings can be completed"},
            status=status.HTTP_400_BAD_REQUEST
        )

    booking.status = 'COMPLETED'
    booking.actual_return_date = timezone.localdate()
    booking.save()

    serializer = BookingSerializer(
        booking,
        context={'request': request}
    )

    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def booking_history(request):

    borrower_bookings = Booking.objects.filter(
        borrower=request.user,
        status='COMPLETED'
    )

    owner_bookings = Booking.objects.filter(
        item__owner=request.user,
        status='COMPLETED'
    )

    bookings = borrower_bookings | owner_bookings

    serializer = BookingSerializer(
        bookings,
        many=True,
        context={'request': request}
    )

    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def get_all(request):

    value = Booking.objects.all()

    serializer = BookingSerializer(
        value,
        many=True,
        context={'request': request}
    )

    return Response({
        "message": "Bookings retrieved successfully",
        "data": serializer.data
    })


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def booking_delete(request, id):

    try:
        booking = Booking.objects.get(id=id)
    except Booking.DoesNotExist:
        return Response(
            {"error": "Booking not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    # Only owner or borrower can delete
    if booking.borrower != request.user and booking.item.owner != request.user:
        return Response(
            {"error": "You cannot delete this booking"},
            status=status.HTTP_403_FORBIDDEN
        )

    # Only finished bookings can be deleted
    if booking.status not in ['COMPLETED', 'REJECTED', 'CANCELLED']:
        return Response(
            {"error": "Only completed, rejected or cancelled bookings can be deleted"},
            status=status.HTTP_400_BAD_REQUEST
        )

    booking.delete()

    return Response(
        {"message": "Booking deleted successfully"},
        status=status.HTTP_200_OK
    )
