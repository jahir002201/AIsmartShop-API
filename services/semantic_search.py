from qdrant_client import models

from django.conf import settings

from .qdrant_service import qdrant_service


class SemanticSearchService:

    def __init__(self):

        self.client = qdrant_service.client
        self.collection_name = qdrant_service.collection_name

    def search(self, query, limit=10):

        if not query or not query.strip():
            return []

        response = self.client.query_points(
            collection_name=self.collection_name,

            query=models.Document(
                text=query.strip(),
                model=settings.QDRANT_EMBEDDING_MODEL
            ),

            query_filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="is_active",
                        match=models.MatchValue(value=True)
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


semantic_search_service = SemanticSearchService()
