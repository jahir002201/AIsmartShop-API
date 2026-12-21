from rest_framework import serializers
from .models import Product, ProductImage


class ProductSerializer(serializers.ModelSerializer):

    category_name = serializers.CharField(
        source='category.name',
        read_only=True
    )

    average_rating = serializers.FloatField(
        read_only=True,
        allow_null=True
    )

    review_count = serializers.IntegerField(
        read_only=True
    )

    class Meta:
        model = Product

        fields = [
            'id',
            'category',
            'category_name',
            'name',
            'slug',
            'sku',
            'description',
            'brand',
            'price',
            'compare_at_price',
            'stock_quantity',
            'is_active',
            'is_featured',
            'average_rating',
            'review_count',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'average_rating',
            'review_count',
            'created_at',
            'updated_at',
        ]

    def validate_name(self, value):
        return value.strip()

    def validate_sku(self, value):
        return value.strip().upper()

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "Price cannot be negative."
            )
        return value

    def validate_compare_at_price(self, value):
        if value is not None and value < 0:
            raise serializers.ValidationError(
                "Compare at price cannot be negative."
            )
        return value

    def validate_category(self, value):
        if not value.is_active:
            raise serializers.ValidationError(
                "Cannot assign an inactive category to a product."
            )
        return value

    def validate(self, attrs):
        price = attrs.get(
            'price',
            self.instance.price if self.instance else None
        )

        compare_at_price = attrs.get(
            'compare_at_price',
            self.instance.compare_at_price if self.instance else None
        )

        if (
            compare_at_price is not None
            and price is not None
            and compare_at_price <= price
        ):
            raise serializers.ValidationError({
                'compare_at_price':
                    'Compare at price must be greater than regular price.'
            })

        return attrs


class ProductImageSerializer(serializers.ModelSerializer):

    class Meta:
        model = ProductImage

        fields = [
            'id',
            'product',
            'image',
            'alt_text',
            'is_primary',
            'display_order',
            'created_at',
        ]

        read_only_fields = [
            'id',
            'product',
            'created_at',
        ]

    def validate_image(self, value):
        max_size = 5 * 1024 * 1024

        if value.size > max_size:
            raise serializers.ValidationError(
                "Image size cannot exceed 5 MB."
            )

        return value
