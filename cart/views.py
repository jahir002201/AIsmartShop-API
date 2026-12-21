from django.db import transaction
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import ValidationError

from .models import Cart, CartItem
from .serializers import (
    CartSerializer,
    CartItemSerializer,
    AddToCartSerializer,
    UpdateCartItemSerializer,
)


def get_user_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


class CartView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cart = get_user_cart(request.user)

        cart = Cart.objects.prefetch_related(
            'items__product__images'
        ).get(pk=cart.pk)

        serializer = CartSerializer(
            cart,
            context={'request': request}
        )

        return Response({
            'success': True,
            'message': 'Cart fetched successfully.',
            'data': serializer.data
        })


class AddCartItemView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = AddToCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product = serializer.validated_data['product']
        quantity = serializer.validated_data['quantity']

        with transaction.atomic():
            product = type(product).objects.select_for_update().get(
                pk=product.pk
            )

            if not product.is_active:
                raise ValidationError({
                    'product_id': 'This product is unavailable.'
                })

            cart = get_user_cart(request.user)

            item = CartItem.objects.select_for_update().filter(
                cart=cart,
                product=product
            ).first()

            new_quantity = quantity

            if item:
                new_quantity += item.quantity

            if new_quantity > product.stock_quantity:
                raise ValidationError({
                    'quantity': 'Requested quantity exceeds available stock.'
                })

            if item:
                item.quantity = new_quantity
                item.save(update_fields=['quantity', 'updated_at'])
            else:
                item = CartItem.objects.create(
                    cart=cart,
                    product=product,
                    quantity=quantity
                )

        response_serializer = CartItemSerializer(
            item,
            context={'request': request}
        )

        return Response({
            'success': True,
            'message': 'Product added to cart successfully.',
            'data': response_serializer.data
        }, status=status.HTTP_201_CREATED)


class CartItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CartItemSerializer
    lookup_url_kwarg = 'item_id'
    http_method_names = ['get', 'patch', 'delete', 'head', 'options']

    def get_queryset(self):
        return CartItem.objects.filter(
            cart__user=self.request.user
        ).select_related(
            'product',
            'cart'
        ).prefetch_related('product__images')

    def get_serializer_class(self):
        if self.request.method == 'PATCH':
            return UpdateCartItemSerializer

        return CartItemSerializer

    def update(self, request, *args, **kwargs):
        partial = True
        instance = self.get_object()

        serializer = self.get_serializer(
            instance,
            data=request.data,
            partial=partial
        )

        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        response_serializer = CartItemSerializer(
            instance,
            context={'request': request}
        )

        return Response({
            'success': True,
            'message': 'Cart quantity updated successfully.',
            'data': response_serializer.data
        })

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.delete()

        return Response(
            {
                'success': True,
                'message': 'Cart item removed successfully.',
                'data': None
            },
            status=status.HTTP_200_OK
        )


class ClearCartView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request):
        cart = get_user_cart(request.user)
        cart.items.all().delete()

        return Response({
            'success': True,
            'message': 'Cart cleared successfully.',
            'data': None
        }, status=status.HTTP_200_OK)
