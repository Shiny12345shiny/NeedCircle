from rest_framework import serializers
from .models import Condition


class ConditionSerializer(serializers.ModelSerializer):

    class Meta:
        model = Condition
        fields = '__all__'
        read_only_fields = ['created_at']