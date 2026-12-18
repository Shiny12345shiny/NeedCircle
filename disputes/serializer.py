
from rest_framework import serializers
from .models import Dispute, Evidence, Appeal, DisputeHistory


class EvidenceSerializer(serializers.ModelSerializer):

    uploaded_by_name = serializers.CharField(
        source='uploaded_by.username',
        read_only=True
    )

    image = serializers.SerializerMethodField()
    image_upload = serializers.ImageField(write_only=True)

    class Meta:
        model = Evidence
        fields = '__all__'
        read_only_fields = ['uploaded_by', 'created_at']

    def to_internal_value(self, data):
        data = data.copy()
        data['image_upload'] = data.get('image')
        data.pop('image', None)
        return super().to_internal_value(data)

    def create(self, validated_data):
        from .supabase_storage import upload_image_to_supabase

        uploaded_image = validated_data.pop('image_upload')
        file_path = upload_image_to_supabase(uploaded_image)

        return Evidence.objects.create(
            image=file_path,
            **validated_data
        )

    def get_image(self, obj):
        from .supabase_storage import get_supabase_image_url

        if not obj.image:
            return None

        image_path = str(obj.image)

        # Existing external image URLs
        if image_path.startswith('http'):
            return image_path

        # Only process Supabase evidence paths
        if not image_path.startswith('evidence/'):
            return None

        try:
            return get_supabase_image_url(image_path)

        except Exception as e:
            print("Supabase image error:", str(e))
            return None


class DisputeSerializer(serializers.ModelSerializer):

    owner_id = serializers.IntegerField(
        source='booking.item.owner.id',
        read_only=True
    )

    item_name = serializers.CharField(
        source='booking.item.name',
        read_only=True
    )

    evidence = EvidenceSerializer(
        many=True,
        read_only=True
    )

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
        read_only_fields = [
            'changed_by',
            'created_at'
        ]
