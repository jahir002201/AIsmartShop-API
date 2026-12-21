from rest_framework import serializers

from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    subtotal = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = OrderItem
        fields = [
            'id',
            'product',
            'product_name',
            'product_sku',
            'unit_price',
            'quantity',
            'subtotal',
        ]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            'id',
            'order_number',
            'items',
            'shipping_full_name',
            'shipping_phone',
            'shipping_address_line',
            'shipping_city',
            'shipping_district',
            'shipping_postal_code',
            'shipping_country',
            'subtotal',
            'shipping_fee',
            'discount_amount',
            'total_amount',
            'payment_method',
            'payment_status',
            'status',
            'customer_note',
            'created_at',
            'updated_at',
        ]
        read_only_fields = fields


class CheckoutSerializer(serializers.Serializer):
    address_id = serializers.IntegerField(min_value=1)
    payment_method = serializers.ChoiceField(
        choices=Order.PAYMENT_METHOD_CHOICES,
        default='cod'
    )
    customer_note = serializers.CharField(
        required=False,
        allow_blank=True
    )


class AdminOrderStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ['status', 'payment_status']
