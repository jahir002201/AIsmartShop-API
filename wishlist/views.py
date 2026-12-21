from django.db import IntegrityError, transaction
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Wishlist, WishlistItem
from .serializers import (
    WishlistSerializer,
    WishlistItemSerializer,
    AddToWishlistSerializer,
)


def get_user_wishlist(user):
    wishlist, _ = Wishlist.objects.get_or_create(user=user)
    return wishlist


class WishlistView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        wishlist = get_user_wishlist(request.user)

        wishlist = Wishlist.objects.prefetch_related(
            Prefetch(
                'items',
                queryset=WishlistItem.objects.select_related(
                    'product'
                ).prefetch_related('product__images')
            )
        ).get(pk=wishlist.pk)

        serializer = WishlistSerializer(
            wishlist,
            context={'request': request}
        )

        return Response({
            'success': True,
            'message': 'Wishlist fetched successfully.',
            'data': serializer.data
        })


class AddWishlistItemView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = AddToWishlistSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product = serializer.validated_data['product']
        wishlist = get_user_wishlist(request.user)

        try:
            with transaction.atomic():
                item, created = WishlistItem.objects.get_or_create(
                    wishlist=wishlist,
                    product=product
                )
        except IntegrityError:
            item = WishlistItem.objects.get(
                wishlist=wishlist,
                product=product
            )
            created = False

        response_serializer = WishlistItemSerializer(
            item,
            context={'request': request}
        )

        if created:
            message = 'Product added to wishlist successfully.'
            response_status = status.HTTP_201_CREATED
        else:
            message = 'Product is already in your wishlist.'
            response_status = status.HTTP_200_OK

        return Response({
            'success': True,
            'message': message,
            'data': response_serializer.data
        }, status=response_status)


class WishlistItemDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, item_id):
        wishlist = get_user_wishlist(request.user)

        item = get_object_or_404(
            WishlistItem,
            id=item_id,
            wishlist=wishlist
        )

        item.delete()

        return Response({
            'success': True,
            'message': 'Wishlist item removed successfully.',
            'data': None
        }, status=status.HTTP_200_OK)


class ClearWishlistView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request):
        wishlist = get_user_wishlist(request.user)
        wishlist.items.all().delete()

        return Response({
            'success': True,
            'message': 'Wishlist cleared successfully.',
            'data': None
        }, status=status.HTTP_200_OK)
