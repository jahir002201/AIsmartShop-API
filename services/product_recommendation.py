from django.conf import settings

from qdrant_client import models

from .qdrant_service import qdrant_service
from .product_embedding import product_embedding_service


class ProductRecommendationService:

    def __init__(self):
        self.client = qdrant_service.client
        self.collection_name = qdrant_service.collection_name

    def get_similar_products(self, product, limit=8):

        if not product.is_active:
            return []

        if limit < 1 or limit > 20:
            raise ValueError("Limit must be between 1 and 20.")

        try:

            product_text = (
                product_embedding_service.build_product_text(product)
            )

            response = self.client.query_points(
                collection_name=self.collection_name,

                query=models.Document(
                    text=product_text,
                    model=settings.QDRANT_EMBEDDING_MODEL
                ),

                query_filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="is_active",
                            match=models.MatchValue(value=True)
                        )
                    ],
                    must_not=[
                        models.HasIdCondition(
                            has_id=[product.id]
                        )
                    ]
                ),

                limit=limit,
                with_payload=True,
                with_vectors=False
            )

            results = []

            for point in response.points:

                results.append({
                    "product_id": int(point.id),
                    "score": float(point.score),
                    "payload": point.payload
                })

            return results

        except Exception:
            raise


product_recommendation_service = ProductRecommendationService()
