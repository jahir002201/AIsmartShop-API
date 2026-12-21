from django.urls import path

from .views import (
    PaymentInitiateView,
    PaymentSuccessView,
    PaymentFailView,
    PaymentCancelView,
    PaymentIPNView,
    PaymentHistoryView,
)

urlpatterns = [
    path(
        "initiate/<str:order_number>/",
        PaymentInitiateView.as_view(),
        name="payment-initiate",
    ),
    path(
        "success/",
        PaymentSuccessView.as_view(),
        name="payment-success",
    ),
    path(
        "fail/",
        PaymentFailView.as_view(),
        name="payment-fail",
    ),
    path(
        "cancel/",
        PaymentCancelView.as_view(),
        name="payment-cancel",
    ),
    path(
        "ipn/",
        PaymentIPNView.as_view(),
        name="payment-ipn",
    ),
    path(
        "history/",
        PaymentHistoryView.as_view(),
        name="payment-history",
    ),
]
