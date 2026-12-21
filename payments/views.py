from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework import status, generics
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from orders.models import Order
from .models import Payment
from .serializers import PaymentSerializer
from .services import (
    initiate_sslcommerz_payment,
    validate_sslcommerz_transaction,
    SSLCommerzError,
)


class PaymentInitiateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, order_number):
        with transaction.atomic():
            order = get_object_or_404(
                Order.objects.select_for_update(),
                order_number=order_number,
                user=request.user,
            )

            if order.payment_method != "sslcommerz":
                return Response(
                    {
                        "success": False,
                        "message": "This order does not use SSLCommerz."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            if order.status == "cancelled":
                return Response(
                    {
                        "success": False,
                        "message": "Cancelled orders cannot be paid."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            if order.payment_status == "paid":
                return Response(
                    {
                        "success": False,
                        "message": "This order has already been paid."
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )

            existing_payment = Payment.objects.filter(
                order=order,
                status__in=["initiated", "pending"]
            ).exists()

            if existing_payment:
                return Response(
                    {
                        "success": False,
                        "message": (
                            "A payment session already exists for this order."
                        )
                    },
                    status=status.HTTP_409_CONFLICT
                )

            payment = Payment.objects.create(
                order=order,
                amount=order.total_amount,
                currency="BDT",
                gateway="sslcommerz",
                status="initiated",
            )

        try:
            gateway_data = initiate_sslcommerz_payment(payment)

        except SSLCommerzError as exc:
            return Response(
                {
                    "success": False,
                    "message": str(exc)
                },
                status=status.HTTP_502_BAD_GATEWAY
            )

        return Response(
            {
                "success": True,
                "message": "Payment session created successfully.",
                "data": gateway_data,
            },
            status=status.HTTP_200_OK
        )


def process_verified_payment(transaction_id, validation_id):
    if not transaction_id or not validation_id:
        raise SSLCommerzError(
            "Transaction ID and Validation ID are required."
        )

    payment = get_object_or_404(
        Payment.objects.select_related("order"),
        transaction_id=transaction_id,
        gateway="sslcommerz",
    )

    # Ask SSLCommerz to verify the transaction server-side.
    validation_data = validate_sslcommerz_transaction(validation_id)

    if validation_data.get("status") not in ["VALID", "VALIDATED"]:
        raise SSLCommerzError("Gateway transaction is not valid.")

    if validation_data.get("tran_id") != payment.transaction_id:
        raise SSLCommerzError("Transaction ID mismatch.")

    if validation_data.get("currency") != payment.currency:
        raise SSLCommerzError("Payment currency mismatch.")

    try:
        validated_amount = Decimal(
            str(validation_data.get("amount"))
        )
    except (InvalidOperation, TypeError, ValueError):
        raise SSLCommerzError("Invalid payment amount from gateway.")

    if validated_amount != payment.amount:
        raise SSLCommerzError("Payment amount mismatch.")

    with transaction.atomic():
        locked_payment = Payment.objects.select_for_update().select_related(
            "order"
        ).get(pk=payment.pk)

        if locked_payment.status == "success":
            return locked_payment

        locked_order = Order.objects.select_for_update().get(
            pk=locked_payment.order_id
        )

        locked_payment.status = "success"
        locked_payment.validation_id = validation_id
        locked_payment.bank_transaction_id = (
            validation_data.get("bank_tran_id", "")
        )
        locked_payment.card_type = validation_data.get(
            "card_type", ""
        )
        locked_payment.gateway_response = validation_data
        locked_payment.save()

        locked_order.payment_status = "paid"

        if locked_order.status == "pending":
            locked_order.status = "confirmed"

        locked_order.save(
            update_fields=[
                "payment_status",
                "status",
                "updated_at",
            ]
        )

    return locked_payment


class PaymentSuccessView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        transaction_id = request.data.get("tran_id")
        validation_id = request.data.get("val_id")

        try:
            payment = process_verified_payment(
                transaction_id,
                validation_id
            )

        except (SSLCommerzError, Payment.DoesNotExist) as exc:
            return Response(
                {
                    "success": False,
                    "message": str(exc),
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            {
                "success": True,
                "message": "Payment verified successfully.",
                "data": PaymentSerializer(payment).data,
            },
            status=status.HTTP_200_OK
        )


class PaymentFailView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        transaction_id = request.data.get("tran_id")

        if not transaction_id:
            return Response(
                {
                    "success": False,
                    "message": "Transaction ID is required."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Callback data alone is not proof of a failed transaction.
        # Keep the payment pending until it can be reconciled.
        payment_exists = Payment.objects.filter(
            transaction_id=transaction_id,
            gateway="sslcommerz",
        ).exists()

        if not payment_exists:
            return Response(
                {
                    "success": False,
                    "message": "Payment not found."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(
            {
                "success": True,
                "message": (
                    "Failure callback received. "
                    "Payment remains pending until verified."
                )
            },
            status=status.HTTP_200_OK
        )


class PaymentCancelView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        transaction_id = request.data.get("tran_id")

        if not transaction_id:
            return Response(
                {
                    "success": False,
                    "message": "Transaction ID is required."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        payment_exists = Payment.objects.filter(
            transaction_id=transaction_id,
            gateway="sslcommerz",
        ).exists()

        if not payment_exists:
            return Response(
                {
                    "success": False,
                    "message": "Payment not found."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(
            {
                "success": True,
                "message": (
                    "Cancellation callback received. "
                    "Payment remains pending until reconciled."
                )
            },
            status=status.HTTP_200_OK
        )


class PaymentIPNView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        transaction_id = request.data.get("tran_id")
        validation_id = request.data.get("val_id")

        try:
            payment = process_verified_payment(
                transaction_id,
                validation_id
            )

        except (SSLCommerzError, Payment.DoesNotExist) as exc:
            return Response(
                {
                    "success": False,
                    "message": str(exc),
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            {
                "success": True,
                "message": "IPN payment verification completed.",
                "data": {
                    "transaction_id": payment.transaction_id,
                    "status": payment.status,
                }
            },
            status=status.HTTP_200_OK
        )


class PaymentHistoryView(generics.ListAPIView):
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Payment.objects.filter(
            order__user=self.request.user
        ).select_related("order")