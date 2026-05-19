"""
Adds cart summary to every template (navbar badge).
"""


def cart_item_count(request):
    """Total quantity of items in the logged-in user's cart."""
    if request.user.is_authenticated:
        from django.db.models import Sum
        from .models import CartItem
        result = CartItem.objects.filter(user=request.user).aggregate(
            total=Sum('quantity')
        )
        count = result['total'] or 0
    else:
        count = 0
    return {'cart_item_count': count}
