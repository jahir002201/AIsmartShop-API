import logging

from django.db import transaction
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from .models import Product

logger = logging.getLogger(__name__)


def sync_product_to_qdrant(product_id):

    from services.product_embedding import product_embedding_service

    try:
        product = Product.objects.select_related(
            'category'
        ).get(pk=product_id)

        result = product_embedding_service.upsert_product(product)

    except Product.DoesNotExist:
        result = product_embedding_service.delete_product(product_id)

    if not result.get('success'):
        logger.error(
            "Qdrant product synchronization failed: %s",
            result
        )


def delete_product_from_qdrant(product_id):

    from services.product_embedding import product_embedding_service

    result = product_embedding_service.delete_product(product_id)

    if not result.get('success'):
        logger.error(
            "Qdrant product deletion failed: %s",
            result
        )


@receiver(post_save, sender=Product)
def product_saved(sender, instance, **kwargs):

    if kwargs.get('raw'):
        return

    product_id = instance.pk

    transaction.on_commit(
        lambda: sync_product_to_qdrant(product_id)
    )


@receiver(post_delete, sender=Product)
def product_deleted(sender, instance, **kwargs):

    product_id = instance.pk

    transaction.on_commit(
        lambda: delete_product_from_qdrant(product_id)
    )
