"""Checkout shipping form."""

from django import forms


class CheckoutForm(forms.Form):
    """Shipping and delivery details collected at checkout."""

    full_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Full name',
        }),
    )
    phone = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '01xxxxxxxxx',
        }),
    )
    address = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Street, building, apartment...',
        }),
    )
    city = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'City',
        }),
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 2,
            'placeholder': 'Optional delivery notes',
        }),
    )
    payment_method = forms.ChoiceField(
        choices=[('cod', 'Cash on Delivery')],
        initial='cod',
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
    )
