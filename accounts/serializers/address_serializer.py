from rest_framework import serializers
from accounts.models import Address


class AddressSerializer(serializers.ModelSerializer):

    class Meta:
        model = Address
        fields = [
            'id',
            'address_type',
            'full_name',
            'phone',
            'address_line',
            'city',
            'district',
            'postal_code',
            'country',
            'is_default',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'created_at',
            'updated_at',
        ]