import logging

from django.db.models import Q, Case, When, Value, IntegerField

from products.models import Product
from .semantic_search import semantic_search_service


logger = logging.getLogger(__name__)


class HybridSearchService:

    def search(self, query, limit=10):

        query = query.strip()

        if not query:
            return []

        #  1. Keyword Search

        keyword_products = Product.objects.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(brand__icontains=query)
            | Q(sku__icontains=query),
            is_active=True
        ).annotate(
            keyword_rank=Case(
                When(name__iexact=query, then=Value(5)),
                When(name__istartswith=query, then=Value(4)),
                When(name__icontains=query, then=Value(3)),
                When(sku__iexact=query, then=Value(5)),
                When(brand__iexact=query, then=Value(4)),
                default=Value(1),
                output_field=IntegerField()
            )
        ).order_by(
            '-keyword_rank',
            'id'
        )[:max(limit * 3, 30)]

        keyword_ids = [
            product.id
            for product in keyword_products
        ]

        # 2. Semantic Search

        semantic_hits = []

        try:
            semantic_hits = semantic_search_service.search(
                query=query,
                limit=max(limit * 3, 30)
            )

        except Exception:
            logger.exception(
                "Semantic search failed during hybrid search."
            )

        semantic_ids = [
            hit['product_id']
            for hit in semantic_hits
        ]

        # 3. Reciprocal Rank Fusion

        combined_scores = {}
        sources = {}

        rrf_constant = 60

        for rank, product_id in enumerate(keyword_ids, start=1):

            score = 1 / (rrf_constant + rank)

            combined_scores[product_id] = (
                combined_scores.get(product_id, 0) + score
            )

            sources.setdefault(product_id, set()).add('keyword')

        for rank, product_id in enumerate(semantic_ids, start=1):

            score = 1 / (rrf_constant + rank)

            combined_scores[product_id] = (
                combined_scores.get(product_id, 0) + score
            )

            sources.setdefault(product_id, set()).add('semantic')

        # 4. Final Ranking

        ranked_results = sorted(
            combined_scores.items(),
            key=lambda item: item[1],
            reverse=True
        )

        results = []

        for product_id, score in ranked_results[:limit]:

            results.append({
                'product_id': product_id,
                'score': round(score, 6),
                'sources': sorted(sources[product_id])
            })

        return results


hybrid_search_service = HybridSearchService()
