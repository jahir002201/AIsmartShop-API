from decimal import Decimal

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.conf import settings

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import ValidationError, PermissionDenied

from accounts.models import Address
from cart.models import Cart, CartItem
from products.models import Product

from .models import Order, OrderItem
from .serializers import (
    OrderSerializer,
    CheckoutSerializer,
    AdminOrderStatusSerializer,
)
from .permissions import IsAdminUserRole


# Configure the shipping fee here.
SHIPPING_FEE = Decimal(str(settings.SHIPPING_FEE))


class CheckoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        address = get_object_or_404(
            Address,
            id=serializer.validated_data['address_id'],
            user=request.user
        )

        payment_method = serializer.validated_data['payment_method']
        customer_note = serializer.validated_data.get(
            'customer_note', ''
        )

        with transaction.atomic():
            cart = Cart.objects.filter(user=request.user).first()

            if not cart:
                raise ValidationError({
                    'cart': 'Your cart is empty.'
                })

            cart_items = list(
                CartItem.objects.select_for_update()
                .filter(cart=cart)
                .order_by('product_id')
            )

            if not cart_items:
                raise ValidationError({
                    'cart': 'Your cart is empty.'
                })

            product_ids = [item.product_id for item in cart_items]

            locked_products = {
                product.id: product
                for product in Product.objects.select_for_update()
                .filter(id__in=product_ids)
                .order_by('id')
            }

            subtotal = Decimal('0.00')
            order_items = []

            for cart_item in cart_items:
                product = locked_products.get(cart_item.product_id)

                if not product or not product.is_active:
                    raise ValidationError({
                        'product': 'A product in your cart is unavailable.'
                    })

                if product.stock_quantity < cart_item.quantity:
                    raise ValidationError({
                        'stock': (
                            f'Insufficient stock for {product.name}. '
                            f'Available stock: {product.stock_quantity}.'
                        )
                    })

                unit_price = product.price
                item_subtotal = unit_price * cart_item.quantity
                subtotal += item_subtotal

                order_items.append({
                    'product': product,
                    'product_name': product.name,
                    'product_sku': product.sku,
                    'unit_price': unit_price,
                    'quantity': cart_item.quantity,
                })

            shipping_fee = SHIPPING_FEE
            discount_amount = Decimal('0.00')
            total_amount = subtotal + shipping_fee - discount_amount

            order = Order.objects.create(
                user=request.user,
                address=address,
                shipping_full_name=address.full_name,
                shipping_phone=address.phone,
                shipping_address_line=address.address_line,
                shipping_city=address.city,
                shipping_district=address.district,
                shipping_postal_code=address.postal_code,
                shipping_country=address.country,
                subtotal=subtotal,
                shipping_fee=shipping_fee,
                discount_amount=discount_amount,
                total_amount=total_amount,
                payment_method=payment_method,
                payment_status=(
                    'pending'
                    if payment_method == 'sslcommerz'
                    else 'unpaid'
                ),
                customer_note=customer_note,
            )

            OrderItem.objects.bulk_create([
                OrderItem(
                    order=order,
                    **item_data
                )
                for item_data in order_items
            ])

            for item_data in order_items:
                product = item_data['product']
                product.stock_quantity -= item_data['quantity']
                product.save(update_fields=['stock_quantity'])

            cart.items.all().delete()

        order = Order.objects.prefetch_related('items').get(pk=order.pk)

        return Response({
            'success': True,
            'message': 'Order placed successfully.',
            'data': OrderSerializer(order).data
        }, status=status.HTTP_201_CREATED)


class OrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(
            user=self.request.user
        ).prefetch_related('items')


class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = 'order_number'

    def get_queryset(self):
        return Order.objects.filter(
            user=self.request.user
        ).prefetch_related('items')


class CancelOrderView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, order_number):
        with transaction.atomic():
            order = get_object_or_404(
                Order.objects.select_for_update(),
                order_number=order_number,
                user=request.user
            )

            if order.status != 'pending':
                raise ValidationError({
                    'status': 'Only pending orders can be cancelled.'
                })

            order_items = list(
                order.items.select_related('product')
            )

            for item in order_items:
                if item.product_id:
                    product = Product.objects.select_for_update().get(
                        pk=item.product_id
                    )
                    product.stock_quantity += item.quantity
                    product.save(update_fields=['stock_quantity'])

            order.status = 'cancelled'
            order.save(update_fields=['status', 'updated_at'])

        return Response({
            'success': True,
            'message': 'Order cancelled successfully.',
            'data': {
                'order_number': order.order_number,
                'status': order.status,
            }
        })



class AdminOrderStatusUpdateView(generics.UpdateAPIView):
    queryset = Order.objects.all()
    serializer_class = AdminOrderStatusSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]
    lookup_field = 'order_number'
    http_method_names = ['patch', 'head', 'options']

    def update(self, request, *args, **kwargs):
        instance = self.get_object()

        serializer = self.get_serializer(
            instance,
            data=request.data,
            partial=True
        )
        serializer.is_valid(raise_exception=True)

        # Prevent reopening cancelled orders
        new_status = serializer.validated_data.get('status')

        if instance.status == 'cancelled':
            if new_status and new_status != 'cancelled':
                raise ValidationError({
                    'status': 'Cancelled orders cannot be reopened.'
                })

        serializer.save()

        return Response({
            'success': True,
            'message': 'Order status updated successfully.',
            'data': OrderSerializer(instance).data
        })
