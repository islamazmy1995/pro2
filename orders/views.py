"""
Checkout, order success, and order history views.
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from cart.models import CartItem
from .forms import CheckoutForm
from .models import Order
from .services import create_order_from_cart


def _get_cart_context(user):
    """Shared cart summary for checkout page."""
    cart_items = CartItem.objects.filter(user=user).select_related('product')
    cart_total = sum(item.line_total for item in cart_items)
    return cart_items, cart_total


@login_required
def checkout(request):
    """Checkout page with shipping form and order summary."""
    cart_items, cart_total = _get_cart_context(request.user)

    if not cart_items.exists():
        messages.warning(request, 'Your cart is empty. Add products before checkout.')
        return redirect('cart')

    # Pre-fill name from user profile if available
    initial = {
        'full_name': request.user.get_full_name() or request.user.username,
    }

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = create_order_from_cart(request.user, form.cleaned_data)
            if order:
                messages.success(
                    request,
                    f'Order #{order.pk} placed successfully! We will contact you soon.',
                )
                return redirect('order_success', pk=order.pk)
            messages.error(request, 'Could not place order. Your cart may be empty.')
            return redirect('cart')
    else:
        form = CheckoutForm(initial=initial)

    context = {
        'form': form,
        'cart_items': cart_items,
        'cart_total': cart_total,
    }
    return render(request, 'checkout.html', context)


@login_required
def order_success(request, pk):
    """Order confirmation page with WhatsApp button."""
    order = get_object_or_404(Order, pk=pk, user=request.user)
    context = {
        'order': order,
        'whatsapp_url': order.get_whatsapp_url(),
    }
    return render(request, 'order_success.html', context)


@login_required
def order_history(request):
    """List all orders for the logged-in user."""
    orders = Order.objects.filter(user=request.user).prefetch_related('items__product')
    return render(request, 'order_history.html', {'orders': orders})


@login_required
def order_detail(request, pk):
    """Single order details with WhatsApp resend option."""
    order = get_object_or_404(
        Order.objects.prefetch_related('items__product'),
        pk=pk,
        user=request.user,
    )
    context = {
        'order': order,
        'whatsapp_url': order.get_whatsapp_url(),
    }
    return render(request, 'order_detail.html', context)
