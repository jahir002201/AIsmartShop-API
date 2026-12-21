from django.db.models import Q

from rest_framework import generics
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.exceptions import ValidationError

from .models import Review
from .serializers import ReviewSerializer
from .permissions import IsReviewOwnerOrAdminOrReadOnly


class ReviewListCreateView(generics.ListCreateAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [
        IsAuthenticatedOrReadOnly,
        IsReviewOwnerOrAdminOrReadOnly,
    ]

    def get_queryset(self):
        queryset = Review.objects.select_related(
            "user", "product"
        )

        user = self.request.user
        product_id = self.request.query_params.get("product")

        # Validate product ID.
        if product_id:
            if not product_id.isdigit() or int(product_id) < 1:
                raise ValidationError({
                    "product": "Product ID must be a valid positive integer."
                })

            queryset = queryset.filter(
                product_id=int(product_id)
            )

        # Admins can see all reviews.
        if user.is_authenticated and (
            user.is_staff or getattr(user, "role", None) == "admin"
        ):
            return queryset

        # Customers can see approved reviews and their own pending reviews.
        if user.is_authenticated:
            return queryset.filter(
                Q(is_approved=True) | Q(user=user)
            )

        # Anonymous users can see approved reviews only.
        return queryset.filter(is_approved=True)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ReviewDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [
        IsAuthenticatedOrReadOnly,
        IsReviewOwnerOrAdminOrReadOnly,
    ]

    def get_queryset(self):
        queryset = Review.objects.select_related(
            "user", "product"
        )

        user = self.request.user

        if user.is_authenticated and (
            user.is_staff or getattr(user, "role", None) == "admin"
        ):
            return queryset

        if user.is_authenticated:
            return queryset.filter(
                Q(is_approved=True) | Q(user=user)
            )

        return queryset.filter(is_approved=True)
