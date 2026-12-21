from django.urls import path

from .views import (
    ProductListCreateView,
    ProductDetailView,
    ProductImageListCreateView,
    ProductImageDetailView,
)

urlpatterns = [
    path('', ProductListCreateView.as_view(), name='product-list-create'),
    path('<slug:slug>/', ProductDetailView.as_view(), name='product-detail'),
    path('<slug:product_slug>/images/', ProductImageListCreateView.as_view(), name='product-image-list-create'),
    path('<slug:product_slug>/images/<int:image_id>/', ProductImageDetailView.as_view(), name='product-image-detail'),
]
