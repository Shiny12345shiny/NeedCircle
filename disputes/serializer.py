from rest_framework import serializers
from .models import Dispute, Evidence, Appeal, DisputeHistory

class EvidenceSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.CharField(
        source='uploaded_by.username',
        read_only=True
    )

    class Meta:
        model = Evidence
        fields = '__all__'
        read_only_fields = ['uploaded_by', 'created_at']


class DisputeSerializer(serializers.ModelSerializer):
    owner_id = serializers.IntegerField(
        source='booking.item.owner.id',
        read_only=True
    )

    item_name = serializers.CharField(
        source='booking.item.name',
        read_only=True
    )

    # Display all evidence images related to this dispute
    evidence = EvidenceSerializer(many=True, read_only=True)

    class Meta:
        model = Dispute
        fields = '__all__'
        read_only_fields = [
            'raised_by',
            'status',
            'created_at',
            'updated_at'
        ]



class AppealSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appeal
        fields = '__all__'
        read_only_fields = [
            'dispute',
            'submitted_by',
            'status',
            'admin_remarks',
            'reviewed_by',
            'created_at',
            'updated_at'
        ]


class DisputeHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = DisputeHistory
        fields = '__all__'
        read_only_fields = ['changed_by', 'created_at']
