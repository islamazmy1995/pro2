"""
Shopping cart views: view cart, add, remove, update quantity.
All cart actions require a logged-in user.
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from products.models import Product
from .models import CartItem
from .utils import safe_redirect


@login_required
def cart_view(request):
    """Display cart items and total price."""
    cart_items = CartItem.objects.filter(user=request.user).select_related('product')
    cart_total = sum(item.line_total for item in cart_items)

    context = {
        'cart_items': cart_items,
        'cart_total': cart_total,
        'is_empty': not cart_items.exists(),
    }
    return render(request, 'cart.html', context)


@login_required
@require_POST
def add_to_cart(request, product_id):
    """Add product to cart or increase quantity if already in cart."""
    product = get_object_or_404(Product, pk=product_id)
    cart_item, created = CartItem.objects.get_or_create(
        user=request.user,
        product=product,
        defaults={'quantity': 1},
    )
    if not created:
        cart_item.quantity += 1
        cart_item.save()
        messages.success(request, f'Increased quantity of "{product.title}" in cart.')
    else:
        messages.success(request, f'"{product.title}" added to cart!')
    return safe_redirect(request, 'cart')


@login_required
@require_POST
def remove_from_cart(request, item_id):
    """Remove a line item from the cart."""
    cart_item = get_object_or_404(CartItem, pk=item_id, user=request.user)
    product_title = cart_item.product.title
    cart_item.delete()
    messages.success(request, f'"{product_title}" removed from cart.')
    return redirect('cart')


@login_required
@require_POST
def update_cart_quantity(request, item_id):
    """Update quantity for a cart line (minimum 1)."""
    cart_item = get_object_or_404(CartItem, pk=item_id, user=request.user)
    try:
        quantity = int(request.POST.get('quantity', 1))
        if quantity < 1:
            quantity = 1
    except (TypeError, ValueError):
        quantity = 1

    cart_item.quantity = quantity
    cart_item.save()
    messages.success(request, 'Cart quantity updated.')
    return redirect('cart')
