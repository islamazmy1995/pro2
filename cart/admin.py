"""Admin panel for shopping cart items."""

from django.contrib import admin
from django.utils.html import format_html
from .models import CartItem


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('user', 'product_thumb', 'product', 'quantity', 'line_total')
    list_filter = ('user', 'product__category')
    search_fields = ('user__username', 'product__title')
    autocomplete_fields = ('user', 'product')
    list_select_related = ('user', 'product')

    @admin.display(description='صورة')
    def product_thumb(self, obj):
        if obj.product.image:
            return format_html(
                '<img src="{}" class="admin-product-thumb" alt="">',
                obj.product.image.url,
            )
        return '—'
