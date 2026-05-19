"""
Order models: Order links User to products via OrderItem lines.
Stores shipping info, payment method, status, and total price.
"""

from decimal import Decimal
from urllib.parse import quote

from django.conf import settings
from django.db import models
from django.contrib.auth.models import User
from products.models import Product


class Order(models.Model):
    """A placed order with shipping details and payment info."""

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    PAYMENT_CHOICES = [
        ('cod', 'Cash on Delivery'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='orders',
    )
    # Shipping form fields
    full_name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20)
    address = models.TextField()
    city = models.CharField(max_length=100)
    notes = models.TextField(blank=True)

    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES, default='cod')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Order #{self.pk} — {self.full_name}'

    @property
    def payment_method_display(self):
        return dict(self.PAYMENT_CHOICES).get(self.payment_method, self.payment_method)

    @property
    def status_display(self):
        return dict(self.STATUS_CHOICES).get(self.status, self.status)

    def get_items_summary(self):
        """Human-readable list of products for WhatsApp / emails."""
        lines = []
        for item in self.items.select_related('product'):
            lines.append(f'• {item.product.title} x{item.quantity} — ${item.line_total}')
        return '\n'.join(lines)

    def build_whatsapp_message(self):
        """Build the order message text for WhatsApp."""
        items_text = self.get_items_summary()
        notes_line = f'\nNotes: {self.notes}' if self.notes else ''
        return (
            f'*New Shoe Store Order #{self.pk}*\n\n'
            f'*Customer:* {self.full_name}\n'
            f'*Phone:* {self.phone}\n'
            f'*Address:* {self.address}\n'
            f'*City:* {self.city}\n'
            f'{notes_line}\n\n'
            f'*Products:*\n{items_text}\n\n'
            f'*Total:* ${self.total_price}\n'
            f'*Payment:* Cash on Delivery\n'
            f'*Status:* {self.status_display}'
        )

    def get_whatsapp_url(self):
        """Return wa.me link with pre-filled order message."""
        number = getattr(settings, 'WHATSAPP_STORE_NUMBER', '201114052908')
        message = quote(self.build_whatsapp_message())
        return f'https://wa.me/{number}?text={message}'


class OrderItem(models.Model):
    """Single product line inside an order (snapshot of price at checkout)."""

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='order_items',
    )
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        unique_together = ['order', 'product']

    def __str__(self):
        return f'{self.product.title} x{self.quantity}'

    @property
    def line_total(self):
        return self.price * self.quantity
