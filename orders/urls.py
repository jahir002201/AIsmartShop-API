from django.urls import path

from .views import (
    CheckoutView,
    OrderListView,
    OrderDetailView,
    CancelOrderView,
    AdminOrderStatusUpdateView,
)

urlpatterns = [
    path('checkout/', CheckoutView.as_view(), name='checkout'),
    path('', OrderListView.as_view(), name='order-list'),
    path('<str:order_number>/', OrderDetailView.as_view(), name='order-detail'),
    path('<str:order_number>/cancel/', CancelOrderView.as_view(), name='order-cancel'),
    path('admin/<str:order_number>/status/', AdminOrderStatusUpdateView.as_view(), name='admin-order-status-update'),
]
