from django.contrib import admin
from .models import Product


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
