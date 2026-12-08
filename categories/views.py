from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Category
from .serializers import CategorySerializer
from .permissions import IsAdminUserRole


class CategoryListCreateView(generics.ListCreateAPIView):

    serializer_class = CategorySerializer

    def get_queryset(self):
        return Category.objects.filter(
            is_active=True
        )

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated(), IsAdminUserRole()]

        return [IsAuthenticated()]


class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):

    serializer_class = CategorySerializer
    lookup_field = 'slug'

    def get_queryset(self):
        return Category.objects.filter(
            is_active=True
        )

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [IsAuthenticated(), IsAdminUserRole()]

        return [IsAuthenticated()]
