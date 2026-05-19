"""Template tags for the custom admin dashboard."""

from django import template
from django.contrib.auth.models import User

register = template.Library()


@register.simple_tag
def get_admin_dashboard_stats():
    """Return counts for the admin dashboard stat cards."""
    from products.models import Product
    from cart.models import CartItem
    from orders.models import Order

    return {
        'total_products': Product.objects.count(),
        'featured_products': Product.objects.filter(is_featured=True).count(),
        'total_users': User.objects.count(),
        'cart_items': CartItem.objects.count(),
        'total_orders': Order.objects.count(),
        'pending_orders': Order.objects.filter(status='pending').count(),
    }
