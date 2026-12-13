from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import NeedRequest,NeedResponse
from .serializer import NeedRequestSerializer,NeedResponseSerializer
from notifications.models import Notification

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def needrequest_list(request):

    if request.method == 'GET':
        requests = NeedRequest.objects.filter(status='OPEN')
        serializer = NeedRequestSerializer(requests, many=True)
        return Response(serializer.data)

    if request.method == 'POST':
        serializer = NeedRequestSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(user=request.user)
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
def update_needrequest_status(request, request_id):

    try:
        needrequest = NeedRequest.objects.get(id=request_id)
    except NeedRequest.DoesNotExist:
        return Response(
            {"error": "Need request not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if needrequest.user != request.user:
        return Response(
            {"error": "Only the request owner can update status"},
            status=status.HTTP_403_FORBIDDEN
        )

    new_status = request.data.get('status')

    if new_status not in ['FULFILLED', 'CANCELLED']:
        return Response(
            {"error": "Invalid status"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if needrequest.status != 'OPEN':
        return Response(
            {"error": "Only open requests can be updated"},
            status=status.HTTP_400_BAD_REQUEST
        )

    needrequest.status = new_status
    needrequest.save()

    serializer = NeedRequestSerializer(needrequest)
    return Response(serializer.data)




@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_needresponse(request, request_id):

    try:
        needrequest = NeedRequest.objects.get(id=request_id)
    except NeedRequest.DoesNotExist:
        return Response(
            {"error": "Need request not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if needrequest.user == request.user:
        return Response(
            {"error": "You cannot respond to your own request"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if needrequest.status != 'OPEN':
        return Response(
            {"error": "Cannot respond to a closed request"},
            status=status.HTTP_400_BAD_REQUEST
        )

    serializer = NeedResponseSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save(
            need_request=needrequest,
            responder=request.user
        )
        Notification.objects.create(user=needrequest.user,
        message=f"{request.user.username}responded to your need:{needrequest.title}",notification_type="RESPONSE")
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )