from rest_framework import serializers
from .models import Handover

class HandoverSerializer(serializers.ModelSerializer):
    item_name = serializers.CharField(source='booking.item.name', read_only=True)

    class Meta:
        model = Handover
        fields = '__all__'
        read_only_fields = [
            'booking', 'owner', 'borrower', 'status',
            'handed_over_at', 'returned_at', 'created_at'
        ]