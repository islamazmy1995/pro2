"""
Forms for creating and updating products.
ModelForm auto-builds fields from the Product model.
"""

from django import forms
from .models import Product


class ProductForm(forms.ModelForm):
    """Form used for Add Product and Update Product pages."""

    class Meta:
        model = Product
        fields = ['title', 'description', 'price', 'category', 'is_featured', 'image']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'is_featured': forms.CheckboxInput(attrs={'class': 'form-check-input ms-0'}),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Product title',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Product description',
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'placeholder': '0.00',
            }),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }
