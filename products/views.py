from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Product
from .serializers import ProductSerializer
from .permissions import IsAdminUserRole
from .pagination import ProductPagination
from .filters import filter_products


class ProductListCreateView(generics.ListCreateAPIView):

    serializer_class = ProductSerializer
    pagination_class = ProductPagination

    def get_queryset(self):
        queryset = Product.objects.select_related(
            'category'
        )

        if self.request.user.role != 'admin':
            queryset = queryset.filter(is_active=True)

        return filter_products(
            queryset,
            self.request.query_params
        )

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated(), IsAdminUserRole()]

        return [IsAuthenticated()]


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):

    serializer_class = ProductSerializer
    lookup_field = 'slug'

    def get_queryset(self):
        queryset = Product.objects.select_related('category')

        if self.request.user.role != 'admin':
            queryset = queryset.filter(is_active=True)

        return queryset

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [IsAuthenticated(), IsAdminUserRole()]

        return [IsAuthenticated()]
