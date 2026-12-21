from decimal import Decimal
from urllib.parse import urljoin

import requests

from django.conf import settings
from django.db import transaction

from .models import Payment


class SSLCommerzError(Exception):
    pass


def get_sslcommerz_urls():
    if settings.SSLCOMMERZ_IS_LIVE:
        base_url = "https://securepay.sslcommerz.com"
    else:
        base_url = "https://sandbox.sslcommerz.com"

    return {
        "init": f"{base_url}/gwprocess/v4/api.php",
        "validate": f"{base_url}/validator/api/validationserverAPI.php",
    }


def get_callback_url(path):
    base_url = getattr(
        settings,
        "PAYMENT_CALLBACK_BASE_URL",
        ""
    ).strip()

    if not base_url:
        raise SSLCommerzError(
            "PAYMENT_CALLBACK_BASE_URL is not configured."
        )

    return urljoin(
        base_url.rstrip("/") + "/",
        path.lstrip("/")
    )


def initiate_sslcommerz_payment(payment):
    if not settings.SSLCOMMERZ_STORE_ID:
        raise SSLCommerzError("SSLCommerz Store ID is missing.")

    if not settings.SSLCOMMERZ_STORE_PASSWORD:
        raise SSLCommerzError("SSLCommerz Store Password is missing.")

    order = payment.order

    amount = Decimal(payment.amount)

    if amount < Decimal("10.00") or amount > Decimal("500000.00"):
        raise SSLCommerzError(
            "Payment amount must be between 10 and 500000 BDT."
        )

    first_item = order.items.first()

    product_name = (
        first_item.product_name
        if first_item
        else "AI Smart Shop Order"
    )

    item_count = sum(
        item.quantity for item in order.items.all()
    )

    urls = get_sslcommerz_urls()

    payload = {
        "store_id": settings.SSLCOMMERZ_STORE_ID,
        "store_passwd": settings.SSLCOMMERZ_STORE_PASSWORD,

        # Transaction information
        "total_amount": str(amount),
        "currency": payment.currency,
        "tran_id": payment.transaction_id,

        # Callback URLs
        "success_url": get_callback_url(
            "api/v1/payments/success/"
        ),
        "fail_url": get_callback_url(
            "api/v1/payments/fail/"
        ),
        "cancel_url": get_callback_url(
            "api/v1/payments/cancel/"
        ),
        "ipn_url": get_callback_url(
            "api/v1/payments/ipn/"
        ),

        # Customer information
        "cus_name": order.shipping_full_name,
        "cus_email": order.user.email,
        "cus_phone": order.shipping_phone,
        "cus_add1": order.shipping_address_line,
        "cus_city": order.shipping_city,
        "cus_postcode": order.shipping_postal_code or "0000",
        "cus_country": order.shipping_country,

        # Shipping information
        "shipping_method": "YES",
        "ship_name": order.shipping_full_name,
        "ship_add1": order.shipping_address_line,
        "ship_city": order.shipping_city,
        "ship_postcode": order.shipping_postal_code or "0000",
        "ship_country": order.shipping_country,

        # Product information
        "num_of_item": max(item_count, 1),
        "product_name": product_name[:255],
        "product_category": "General",
        "product_profile": "general",

        # Custom transaction references
        "value_a": payment.transaction_id,
        "value_b": order.order_number,
    }

    try:
        response = requests.post(
            urls["init"],
            data=payload,
            timeout=30
        )
        response.raise_for_status()
        data = response.json()

    except (requests.RequestException, ValueError) as exc:
        with transaction.atomic():
            locked_payment = Payment.objects.select_for_update().get(
                pk=payment.pk
            )
            locked_payment.status = "failed"
            locked_payment.gateway_response = {
                "error": str(exc)
            }
            locked_payment.save(
                update_fields=[
                    "status",
                    "gateway_response",
                    "updated_at"
                ]
            )

        raise SSLCommerzError(
            "Unable to connect to SSLCommerz."
        ) from exc

    with transaction.atomic():
        locked_payment = Payment.objects.select_for_update().get(
            pk=payment.pk
        )

        locked_payment.gateway_response = data

        if (
            data.get("status") == "SUCCESS"
            and data.get("GatewayPageURL")
        ):
            locked_payment.status = "pending"
            locked_payment.session_key = data.get(
                "sessionkey", ""
            )
        else:
            locked_payment.status = "failed"

        locked_payment.save(
            update_fields=[
                "status",
                "session_key",
                "gateway_response",
                "updated_at"
            ]
        )

    if locked_payment.status != "pending":
        raise SSLCommerzError(
            data.get("failedreason")
            or "SSLCommerz session creation failed."
        )

    return {
        "transaction_id": locked_payment.transaction_id,
        "gateway_url": data["GatewayPageURL"],
        "status": locked_payment.status,
    }


def validate_sslcommerz_transaction(validation_id):
    if not validation_id:
        raise SSLCommerzError("Validation ID is required.")

    urls = get_sslcommerz_urls()

    params = {
        "val_id": validation_id,
        "store_id": settings.SSLCOMMERZ_STORE_ID,
        "store_passwd": settings.SSLCOMMERZ_STORE_PASSWORD,
        "format": "json",
    }

    try:
        response = requests.get(
            urls["validate"],
            params=params,
            timeout=30
        )
        response.raise_for_status()
        return response.json()

    except (requests.RequestException, ValueError) as exc:
        raise SSLCommerzError(
            "Unable to validate SSLCommerz transaction."
        ) from exc
