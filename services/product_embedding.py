from qdrant_client import models

from .qdrant_service import qdrant_service


class ProductEmbeddingService:

    def __init__(self):
        self.client = qdrant_service.client
        self.collection_name = qdrant_service.collection_name

    def build_product_text(self, product):

        category_name = (
            product.category.name
            if product.category
            else ""
        )

        return (
            f"Product: {product.name}. "
            f"Description: {product.description}. "
            f"Brand: {product.brand}. "
            f"Category: {category_name}. "
            f"SKU: {product.sku}."
        )

    def upsert_product(self, product):

        try:

            if not product.is_active:
                return self.delete_product(product.id)

            product_text = self.build_product_text(product)

            self.client.upsert(
                collection_name=self.collection_name,
                points=[
                    models.PointStruct(
                        id=product.id,
                        vector=models.Document(
                            text=product_text,
                            model="sentence-transformers/all-minilm-l6-v2"
                        ),
                        payload={
                            "product_id": product.id,
                            "name": product.name,
                            "slug": product.slug,
                            "sku": product.sku,
                            "brand": product.brand,
                            "category_id": product.category_id,
                            "category_name": product.category.name,
                            "price": float(product.price),
                            "is_featured": product.is_featured,
                            "is_active": product.is_active,
                        }
                    )
                ]
            )

            return {
                "success": True,
                "message": "Product embedding stored successfully.",
                "product_id": product.id
            }

        except Exception as error:

            return {
                "success": False,
                "message": "Product embedding failed.",
                "error": str(error)
            }

    def delete_product(self, product_id):

        try:

            self.client.delete(
                collection_name=self.collection_name,
                points_selector=models.PointIdsList(
                    points=[product_id]
                )
            )

            return {
                "success": True,
                "message": "Product vector deleted successfully.",
                "product_id": product_id
            }

        except Exception as error:

            return {
                "success": False,
                "message": "Product vector deletion failed.",
                "error": str(error)
            }


product_embedding_service = ProductEmbeddingService()
