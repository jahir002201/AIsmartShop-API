from django.db.models import Avg, Count, Q

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.exceptions import NotFound

from .models import Product, ProductImage
from .serializers import ProductSerializer, ProductImageSerializer
from .permissions import IsAdminUserRole
from .pagination import ProductPagination
from .filters import filter_products


class ProductListCreateView(generics.ListCreateAPIView):

    serializer_class = ProductSerializer
    pagination_class = ProductPagination

    def get_queryset(self):

        queryset = Product.objects.select_related(
            'category'
        ).annotate(
            average_rating=Avg(
                'reviews__rating',
                filter=Q(reviews__is_approved=True)
            ),
            review_count=Count(
                'reviews',
                filter=Q(reviews__is_approved=True),
                distinct=True
            )
        )

        if self.request.user.role != 'admin':
            queryset = queryset.filter(is_active=True)

        return filter_products(
            queryset,
            self.request.query_params
        )

    def get_permissions(self):

        if self.request.method == 'POST':
            return [
                IsAuthenticated(),
                IsAdminUserRole()
            ]

        return [
            IsAuthenticated()
        ]


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):

    serializer_class = ProductSerializer
    lookup_field = 'slug'

    def get_queryset(self):

        queryset = Product.objects.select_related(
            'category'
        ).annotate(
            average_rating=Avg(
                'reviews__rating',
                filter=Q(reviews__is_approved=True)
            ),
            review_count=Count(
                'reviews',
                filter=Q(reviews__is_approved=True),
                distinct=True
            )
        )

        if self.request.user.role != 'admin':
            queryset = queryset.filter(is_active=True)

        return queryset

    def get_permissions(self):

        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [
                IsAuthenticated(),
                IsAdminUserRole()
            ]

        return [
            IsAuthenticated()
        ]


class ProductImageListCreateView(generics.ListCreateAPIView):

    serializer_class = ProductImageSerializer

    parser_classes = [
        MultiPartParser,
        FormParser
    ]

    def get_product(self):

        product = generics.get_object_or_404(
            Product.objects.all(),
            slug=self.kwargs['product_slug']
        )

        if (
            not product.is_active
            and self.request.user.role != 'admin'
        ):
            raise NotFound("Product not found.")

        return product

    def get_queryset(self):

        product = self.get_product()

        return ProductImage.objects.filter(
            product=product
        )

    def perform_create(self, serializer):

        product = self.get_product()

        if serializer.validated_data.get('is_primary'):

            ProductImage.objects.filter(
                product=product,
                is_primary=True
            ).update(is_primary=False)

        serializer.save(product=product)

    def get_permissions(self):

        if self.request.method == 'POST':
            return [
                IsAuthenticated(),
                IsAdminUserRole()
            ]

        return [
            IsAuthenticated()
        ]


class ProductImageDetailView(generics.RetrieveDestroyAPIView):

    serializer_class = ProductImageSerializer

    lookup_url_kwarg = 'image_id'

    def get_queryset(self):

        return ProductImage.objects.filter(
            product__slug=self.kwargs['product_slug']
        ).select_related('product')

    def get_permissions(self):

        if self.request.method == 'DELETE':
            return [
                IsAuthenticated(),
                IsAdminUserRole()
            ]

        return [
            IsAuthenticated()
        ]
