
from rest_framework import serializers
from .models import Booking


class BookingSerializer(serializers.ModelSerializer):

    item_name = serializers.CharField(
        source='item.name',
        read_only=True
    )

    owner_id = serializers.IntegerField(
        source='item.owner.id',
        read_only=True
    )

    owner_name = serializers.SerializerMethodField()
    owner_phone = serializers.SerializerMethodField()

    def get_owner_name(self, obj):
        request = self.context.get('request')

        if (
            obj.status == 'ACCEPTED'
            and request
            and request.user == obj.borrower
        ):
            owner = obj.item.owner
            return owner.get_full_name() or owner.username

        return None

    def get_owner_phone(self, obj):
        request = self.context.get('request')

        if (
            obj.status == 'ACCEPTED'
            and request
            and request.user == obj.borrower
        ):
            return obj.item.owner.phone

        return None

    class Meta:
        model = Booking
        fields = '__all__'
        read_only_fields = [
            'borrower',
            'status',
            'created_at',
            'actual_return_date'
        ]
