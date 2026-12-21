from rest_framework import serializers

from .models import Review
from orders.models import OrderItem


class ReviewSerializer(serializers.ModelSerializer):
    username = serializers.CharField(
        source="user.username",
        read_only=True
    )
    product_name = serializers.CharField(
        source="product.name",
        read_only=True
    )

    class Meta:
        model = Review
        fields = [
            "id",
            "user",
            "username",
            "product",
            "product_name",
            "rating",
            "title",
            "comment",
            "is_approved",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "user",
            "username",
            "product_name",
            "created_at",
            "updated_at",
        ]

    def validate_is_approved(self, value):
        request = self.context.get("request")

        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError(
                "Authentication required."
            )

        user = request.user
        is_admin = (
            user.is_staff
            or getattr(user, "role", None) == "admin"
        )

        if not is_admin:
            raise serializers.ValidationError(
                "Only admins can change review approval status."
            )

        return value

  
    def validate(self, attrs):
        request = self.context.get("request")

        if not request:
            return attrs

        product = attrs.get(
            "product",
            getattr(self.instance, "product", None)
        )

        if (
            self.instance
            and product
            and product.pk != self.instance.product_id
        ):
            raise serializers.ValidationError({
                "product": "You cannot change the product of an existing review."
            })

        if request.method == "POST":
            if Review.objects.filter(
                user=request.user,
                product=product
            ).exists():
                raise serializers.ValidationError(
                    "You have already reviewed this product."
                )

            purchased = OrderItem.objects.filter(
                order__user=request.user,
                order__status="delivered",
                product=product
            ).exists()

            if not purchased:
                raise serializers.ValidationError(
                    "You can only review products from delivered orders."
                )

        return attrs
