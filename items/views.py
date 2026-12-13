from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .models import Item
from .serializer import ItemSerializer


# GET all items and POST a new item
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def item_list(request):

    # GET - View all items
    if request.method == 'GET':

        items = Item.objects.all()

        serializer = ItemSerializer(items, many=True)

        return Response(serializer.data)


    # POST - Create a new item
    
    # POST - Create one or multiple items
    elif request.method == 'POST':

        serializer = ItemSerializer(
            data=request.data,
            many=isinstance(request.data, list)
        )

        if serializer.is_valid():

            serializer.save(owner=request.user)

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# GET, PUT, PATCH and DELETE a single item
@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def item_detail(request, id):

    try:
        item = Item.objects.get(id=id)

    except Item.DoesNotExist:

        return Response(
            {'error': 'Item not found'},
            status=status.HTTP_404_NOT_FOUND
        )


    # GET - View one item
    if request.method == 'GET':

        serializer = ItemSerializer(item)

        return Response(serializer.data)


    # Check whether the logged-in user owns this item
    if item.owner != request.user:

        return Response(
            {'error': 'You cannot modify another user item'},
            status=status.HTTP_403_FORBIDDEN
        )


    # PUT - Full update
    elif request.method == 'PUT':

        serializer = ItemSerializer(
            item,
            data=request.data
        )

        if serializer.is_valid():

            serializer.save(owner=request.user)

            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    # PATCH - Partial update
    elif request.method == 'PATCH':

        serializer = ItemSerializer(
            item,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():

            serializer.save(owner=request.user)

            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


    # DELETE - Delete an item
    elif request.method == 'DELETE':

        item.delete()

        return Response(
            {'message': 'Item deleted successfully'},
            status=status.HTTP_200_OK
        )
