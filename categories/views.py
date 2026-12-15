from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import Category
from .serializer import CategorySerializer


# GET all categories and POST a new category
@api_view(['GET', 'POST'])
def category_list(request):

    if request.method == 'GET':

        categories = Category.objects.all()

        serializer = CategorySerializer(categories, many=True)

        return Response(serializer.data)


    elif request.method == 'POST':
        data = request.data
        serializer = CategorySerializer(
            data=data,
            many=isinstance(data, list)
        )

        if serializer.is_valid():

            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# GET, PUT, PATCH and DELETE a single category
@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def category_detail(request, id):

    try:
        category = Category.objects.get(id=id)

    except Category.DoesNotExist:

        return Response(
            {'error': 'Category not found'},
            status=status.HTTP_404_NOT_FOUND
        )


    # GET - View one category
    if request.method == 'GET':

        serializer = CategorySerializer(category)

        return Response(serializer.data)


    # PUT - Full update
    elif request.method == 'PUT':

        serializer = CategorySerializer(
            category,
            data=request.data
        )

        if serializer.is_valid():

            serializer.save()

            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


    # PATCH - Partial update
    elif request.method == 'PATCH':

        serializer = CategorySerializer(
            category,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():

            serializer.save()

            return Response(serializer.data)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


    # DELETE - Delete one category
    elif request.method == 'DELETE':

        category.delete()

        return Response(
            {'message': 'Category deleted successfully'},
            status=status.HTTP_200_OK
        )
