from decimal import Decimal, InvalidOperation

from django.db.models import Q
from rest_framework.exceptions import ValidationError


def filter_products(queryset, params):
    search = params.get('search')
    category = params.get('category')
    brand = params.get('brand')
    min_price = params.get('min_price')
    max_price = params.get('max_price')
    featured = params.get('is_featured')
    ordering = params.get('ordering')

    if search:
        queryset = queryset.filter(
            Q(name__icontains=search)
            | Q(description__icontains=search)
            | Q(brand__icontains=search)
            | Q(sku__icontains=search)
        )

    if category:
        queryset = queryset.filter(category__slug=category)

    if brand:
        queryset = queryset.filter(brand__iexact=brand)

    def parse_price(value, field_name):
        try:
            price = Decimal(value)

            if not price.is_finite() or price < 0:
                raise ValueError

            return price

        except (InvalidOperation, ValueError, TypeError):
            raise ValidationError({
                field_name: 'Enter a valid non-negative price.'
            })

    min_value = None
    max_value = None

    if min_price not in (None, ''):
        min_value = parse_price(min_price, 'min_price')
        queryset = queryset.filter(price__gte=min_value)

    if max_price not in (None, ''):
        max_value = parse_price(max_price, 'max_price')
        queryset = queryset.filter(price__lte=max_value)

    if (
        min_value is not None
        and max_value is not None
        and min_value > max_value
    ):
        raise ValidationError({
            'price': 'Minimum price cannot exceed maximum price.'
        })

    if featured is not None:
        if featured.lower() not in ('true', 'false'):
            raise ValidationError({
                'is_featured': 'Use true or false.'
            })

        queryset = queryset.filter(
            is_featured=featured.lower() == 'true'
        )

    allowed_ordering = [
        'price',
        '-price',
        'name',
        '-name',
        '-created_at',
        'created_at',
    ]

    if ordering:
        if ordering not in allowed_ordering:
            raise ValidationError({
                'ordering': 'Invalid ordering field.'
            })

        queryset = queryset.order_by(ordering)

    return queryset
