import uuid

from django.db import models
from orders.models import Order


def generate_transaction_id():
    return f"TXN-{uuid.uuid4().hex[:16].upper()}"


class Payment(models.Model):
    STATUS_CHOICES = [
        ("initiated", "Initiated"),
        ("pending", "Pending"),
        ("success", "Success"),
        ("failed", "Failed"),
        ("cancelled", "Cancelled"),
        ("refunded", "Refunded"),
    ]

    order = models.ForeignKey(
        Order,
        on_delete=models.PROTECT,
        related_name="payments"
    )

    transaction_id = models.CharField(
        max_length=30,
        unique=True,
        default=generate_transaction_id
    )

    gateway = models.CharField(
        max_length=30,
        default="sslcommerz"
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    currency = models.CharField(
        max_length=10,
        default="BDT"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="initiated"
    )

    session_key = models.CharField(
        max_length=100,
        blank=True
    )

    validation_id = models.CharField(
        max_length=100,
        blank=True
    )

    bank_transaction_id = models.CharField(
        max_length=150,
        blank=True
    )

    card_type = models.CharField(
        max_length=100,
        blank=True
    )

    gateway_response = models.JSONField(
        default=dict,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["transaction_id"]),
            models.Index(fields=["status"]),
            models.Index(fields=["order"]),
        ]

    def __str__(self):
        return f"{self.transaction_id} - {self.status}"
