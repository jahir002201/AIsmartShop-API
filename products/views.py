from django.db.models import Avg, Count, Q

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.exceptions import NotFound

from .models import Product, ProductImage
from .serializers import ProductSerializer, ProductImageSerializer
from .permissions import IsAdminUserRole
from .pagination import ProductPagination
from .filters import filter_products
from rest_framework.exceptions import ValidationError, APIException
from rest_framework.response import Response
from services.semantic_search import semantic_search_service
from services.hybrid_search import hybrid_search_service
from services.product_recommendation import product_recommendation_service

import logging

class ProductListCreateView(generics.ListCreateAPIView):

    serializer_class = ProductSerializer
    pagination_class = ProductPagination

    def get_queryset(self):

        queryset = Product.objects.select_related(
            'category'
        ).annotate(
            average_rating=Avg(
                'reviews__rating',
                filter=Q(reviews__is_approved=True)
            ),
            review_count=Count(
                'reviews',
                filter=Q(reviews__is_approved=True),
                distinct=True
            )
        )

        if self.request.user.role != 'admin':
            queryset = queryset.filter(is_active=True)

        return filter_products(
            queryset,
            self.request.query_params
        )

    def get_permissions(self):

        if self.request.method == 'POST':
            return [
                IsAuthenticated(),
                IsAdminUserRole()
            ]

        return [
            IsAuthenticated()
        ]


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):

    serializer_class = ProductSerializer
    lookup_field = 'slug'

    def get_queryset(self):

        queryset = Product.objects.select_related(
            'category'
        ).annotate(
            average_rating=Avg(
                'reviews__rating',
                filter=Q(reviews__is_approved=True)
            ),
            review_count=Count(
                'reviews',
                filter=Q(reviews__is_approved=True),
                distinct=True
            )
        )

        if self.request.user.role != 'admin':
            queryset = queryset.filter(is_active=True)

        return queryset

    def get_permissions(self):

        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [
                IsAuthenticated(),
                IsAdminUserRole()
            ]

        return [
            IsAuthenticated()
        ]


class ProductImageListCreateView(generics.ListCreateAPIView):

    serializer_class = ProductImageSerializer

    parser_classes = [
        MultiPartParser,
        FormParser
    ]

    def get_product(self):

        product = generics.get_object_or_404(
            Product.objects.all(),
            slug=self.kwargs['product_slug']
        )

        if (
            not product.is_active
            and self.request.user.role != 'admin'
        ):
            raise NotFound("Product not found.")

        return product

    def get_queryset(self):

        product = self.get_product()

        return ProductImage.objects.filter(
            product=product
        )

    def perform_create(self, serializer):

        product = self.get_product()

        if serializer.validated_data.get('is_primary'):

            ProductImage.objects.filter(
                product=product,
                is_primary=True
            ).update(is_primary=False)

        serializer.save(product=product)

    def get_permissions(self):

        if self.request.method == 'POST':
            return [
                IsAuthenticated(),
                IsAdminUserRole()
            ]

        return [
            IsAuthenticated()
        ]


class ProductImageDetailView(generics.RetrieveDestroyAPIView):

    serializer_class = ProductImageSerializer

    lookup_url_kwarg = 'image_id'

    def get_queryset(self):

        return ProductImage.objects.filter(
            product__slug=self.kwargs['product_slug']
        ).select_related('product')

    def get_permissions(self):

        if self.request.method == 'DELETE':
            return [
                IsAuthenticated(),
                IsAdminUserRole()
            ]

        return [
            IsAuthenticated()
        ]


class SemanticSearchUnavailable(APIException):
    status_code = 503
    default_detail = "Semantic search service is temporarily unavailable."
    default_code = "semantic_search_unavailable"


class SemanticProductSearchView(generics.GenericAPIView):

    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):

        query = request.query_params.get('q', '').strip()

        if not query:
            raise ValidationError({
                "q": "Search query is required."
            })

        if len(query) > 500:
            raise ValidationError({
                "q": "Search query cannot exceed 500 characters."
            })

        try:
            limit = int(request.query_params.get('limit', 10))
        except (TypeError, ValueError):
            raise ValidationError({
                "limit": "Limit must be a valid integer."
            })

        if limit < 1 or limit > 20:
            raise ValidationError({
                "limit": "Limit must be between 1 and 20."
            })

        try:
            hits = semantic_search_service.search(
                query=query,
                limit=limit
            )
        except Exception:
            import logging
            logger = logging.getLogger(__name__)
            logger.exception("Qdrant semantic search failed.")
            raise SemanticSearchUnavailable()

        product_ids = [
            hit['product_id']
            for hit in hits
        ]

        products = Product.objects.filter(
            id__in=product_ids,
            is_active=True
        ).select_related(
            'category'
        ).annotate(
            average_rating=Avg(
                'reviews__rating',
                filter=Q(reviews__is_approved=True)
            ),
            review_count=Count(
                'reviews',
                filter=Q(reviews__is_approved=True),
                distinct=True
            )
        )

        product_map = {
            product.id: product
            for product in products
        }

        results = []

        for hit in hits:

            product = product_map.get(
                hit['product_id']
            )

            if product is None:
                continue

            product_data = self.get_serializer(product).data

            product_data['similarity_score'] = round(
                hit['score'],
                6
            )

            results.append(product_data)

        return Response({
            "success": True,
            "message": "Semantic search completed successfully.",
            "query": query,
            "count": len(results),
            "results": results
        })


class HybridProductSearchView(generics.GenericAPIView):

    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):

        query = request.query_params.get('q', '').strip()

        if not query:
            raise ValidationError({
                "q": "Search query is required."
            })

        if len(query) > 500:
            raise ValidationError({
                "q": "Search query cannot exceed 500 characters."
            })

        try:
            limit = int(request.query_params.get('limit', 10))
        except (TypeError, ValueError):
            raise ValidationError({
                "limit": "Limit must be a valid integer."
            })

        if limit < 1 or limit > 20:
            raise ValidationError({
                "limit": "Limit must be between 1 and 20."
            })

        try:
            hits = hybrid_search_service.search(
                query=query,
                limit=limit
            )

        except Exception:
            import logging
            logger = logging.getLogger(__name__)
            logger.exception("Hybrid search failed.")

            raise APIException(
                "Hybrid search service is temporarily unavailable."
            )

        product_ids = [
            hit['product_id']
            for hit in hits
        ]

        products = Product.objects.filter(
            id__in=product_ids,
            is_active=True
        ).select_related(
            'category'
        ).annotate(
            average_rating=Avg(
                'reviews__rating',
                filter=Q(reviews__is_approved=True)
            ),
            review_count=Count(
                'reviews',
                filter=Q(reviews__is_approved=True),
                distinct=True
            )
        )

        product_map = {
            product.id: product
            for product in products
        }

        results = []

        for hit in hits:

            product = product_map.get(hit['product_id'])

            if product is None:
                continue

            product_data = self.get_serializer(product).data

            product_data['hybrid_score'] = hit['score']
            product_data['search_sources'] = hit['sources']

            results.append(product_data)

        return Response({
            "success": True,
            "message": "Hybrid search completed successfully.",
            "query": query,
            "count": len(results),
            "results": results
        })


class ProductRecommendationView(generics.GenericAPIView):

    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request, slug, *args, **kwargs):

        try:
            limit = int(request.query_params.get('limit', 8))
        except (TypeError, ValueError):
            raise ValidationError({
                "limit": "Limit must be a valid integer."
            })

        if limit < 1 or limit > 20:
            raise ValidationError({
                "limit": "Limit must be between 1 and 20."
            })

        product = generics.get_object_or_404(
            Product.objects.filter(is_active=True),
            slug=slug
        )

        try:
            hits = product_recommendation_service.get_similar_products(
                product=product,
                limit=limit
            )

        except Exception:
            logger = logging.getLogger(__name__)
            logger.exception("Product recommendation failed.")

            raise APIException(
                "Product recommendation service is temporarily unavailable."
            )

        product_ids = [
            hit['product_id']
            for hit in hits
        ]

        recommended_products = Product.objects.filter(
            id__in=product_ids,
            is_active=True
        ).select_related(
            'category'
        ).annotate(
            average_rating=Avg(
                'reviews__rating',
                filter=Q(reviews__is_approved=True)
            ),
            review_count=Count(
                'reviews',
                filter=Q(reviews__is_approved=True),
                distinct=True
            )
        )

        product_map = {
            item.id: item
            for item in recommended_products
        }

        results = []

        for hit in hits:

            recommended_product = product_map.get(
                hit['product_id']
            )

            if recommended_product is None:
                continue

            product_data = self.get_serializer(
                recommended_product
            ).data

            product_data['similarity_score'] = round(
                hit['score'],
                6
            )

            results.append(product_data)

        return Response({
            "success": True,
            "message": "Product recommendations fetched successfully.",
            "source_product": {
                "id": product.id,
                "name": product.name,
                "slug": product.slug
            },
            "count": len(results),
            "results": results
        })
