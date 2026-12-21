from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        "transaction_id",
        "order",
        "amount",
        "gateway",
        "status",
        "created_at",
    )

    list_filter = ("status", "gateway", "currency")
    search_fields = (
        "transaction_id",
        "order__order_number",
        "bank_transaction_id",
    )

    readonly_fields = (
        "transaction_id",
        "order",
        "gateway",
        "amount",
        "currency",
        "session_key",
        "validation_id",
        "bank_transaction_id",
        "card_type",
        "gateway_response",
        "created_at",
        "updated_at",
    )
