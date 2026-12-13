
from rest_framework import serializers
from .models import NeedRequest, NeedResponse


class NeedResponseSerializer(serializers.ModelSerializer):

    class Meta:
        model = NeedResponse
        fields = '__all__'
        read_only_fields = [
            'responder',
            'created_at'
        ]


class NeedRequestSerializer(serializers.ModelSerializer):

    responses = NeedResponseSerializer(many=True, read_only=True)

    class Meta:
        model = NeedRequest
        fields = '__all__'
        read_only_fields = [
            'user',
            'status',
            'created_at'
        ]
