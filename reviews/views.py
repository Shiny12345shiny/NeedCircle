from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import Review
from .serializer import ReviewSerializer
from bookings.models import Booking

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def review_list(request):

    if request.method == 'GET':
        reviews = Review.objects.all()
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)

    if request.method == 'POST':
        serializer = ReviewSerializer(data=request.data)

        if serializer.is_valid():
            booking_id = request.data.get('booking')

            try:
                booking = Booking.objects.get(id=booking_id)
            except Booking.DoesNotExist:
                return Response({"error": "Invalid booking ID"}, status=status.HTTP_404_NOT_FOUND)

            if request.user == booking.item.owner:
                reviewed_user = booking.borrower
            elif request.user == booking.borrower:
                reviewed_user = booking.item.owner
            else:
                return Response(
        {"error": "You are not part of this booking"},
        status=status.HTTP_403_FORBIDDEN)
            if Review.objects.filter(booking=booking,reviewer=request.user).exists():
                return Response(
        {"error": "You have already reviewed this booking"},
        status=status.HTTP_400_BAD_REQUEST
    )

            serializer.save(reviewer=request.user, reviewed_user=reviewed_user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)