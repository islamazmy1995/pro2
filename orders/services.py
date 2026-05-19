"""
Order placement logic: create order from cart and clear cart items.
"""

from decimal import Decimal
from django.db import transaction

from cart.models import CartItem
from .models import Order, OrderItem


@transaction.atomic
def create_order_from_cart(user, shipping_data):
    """
    Create an Order + OrderItems from the user's cart, then clear the cart.
    Returns the new Order instance.
    """
    cart_items = list(
        CartItem.objects.filter(user=user).select_related('product')
    )
    if not cart_items:
        return None

    total = sum(item.line_total for item in cart_items)

    order = Order.objects.create(
        user=user,
        full_name=shipping_data['full_name'],
        phone=shipping_data['phone'],
        address=shipping_data['address'],
        city=shipping_data['city'],
        notes=shipping_data.get('notes', ''),
        total_price=Decimal(total),
        payment_method=shipping_data.get('payment_method', 'cod'),
        status='pending',
    )

    for item in cart_items:
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.product.price,
        )

    CartItem.objects.filter(user=user).delete()
    return order
