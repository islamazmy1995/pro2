"""
Product model for the shoe store.
Each product has a title, description, price, image, and creation date.
"""

from django.db import models


class Product(models.Model):
    """Represents a single shoe product in the store."""

    CATEGORY_CHOICES = [
        ('running', 'Running'),
        ('casual', 'Casual'),
        ('sports', 'Sports'),
        ('boots', 'Boots'),
        ('sandals', 'Sandals'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='casual')
    is_featured = models.BooleanField(default=False, help_text='Show in featured section on home page')
    # ImageField requires Pillow; files are saved to MEDIA_ROOT/products/
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']  # Newest products first

    def __str__(self):
        return self.title
