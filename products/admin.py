from django.contrib import admin
from .models import Product, ProductImage


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'sku',
        'category',
        'price',
        'stock_quantity',
        'is_active',
        'is_featured',
        'created_at',
    )

    list_filter = (
        'category',
        'is_active',
        'is_featured',
        'created_at',
    )

    search_fields = (
        'name',
        'sku',
        'brand',
        'description',
    )

    prepopulated_fields = {
        'slug': ('name',)
    }

    ordering = ('-created_at',)

    readonly_fields = (
        'created_at',
        'updated_at',
    )

    list_per_page = 20


from .models import ProductImage


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'product',
        'is_primary',
        'display_order',
        'created_at',
    )

    list_filter = (
        'is_primary',
        'created_at',
    )

    search_fields = (
        'product__name',
        'product__sku',
        'alt_text',
    )

    ordering = ('product', 'display_order')
