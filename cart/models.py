"""
Cart model: links each User to Products with a quantity.
One row per (user, product) pair; quantity can be updated.
"""

from django.db import models
from django.contrib.auth.models import User
from products.models import Product


class CartItem(models.Model):
    """
    A line item in a user's shopping cart.
    user + product are foreign keys; quantity defaults to 1.
    """

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='cart_items',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='cart_items',
    )
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        # Each user can only have one cart row per product
        unique_together = ['user', 'product']

    def __str__(self):
        return f'{self.user.username} - {self.product.title} x{self.quantity}'

    @property
    def line_total(self):
        """Price for this line: product price × quantity."""
        return self.product.price * self.quantity
