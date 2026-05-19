"""
Authentication views: register, login, logout.
Uses Django's built-in auth system and session handling.
"""

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import redirect, render

from .forms import RegisterForm


def register_view(request):
    """Create a new user account."""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Log in immediately after registration
            messages.success(request, 'Welcome! Your account has been created.')
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'register.html', {'form': form})


def login_view(request):
    """Log in an existing user (session is created automatically)."""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('home')
    else:
        form = AuthenticationForm()

    # Add Bootstrap classes to login form fields
    form.fields['username'].widget.attrs.update({
        'class': 'form-control form-control-lg',
        'placeholder': 'Your username',
        'autocomplete': 'username',
    })
    form.fields['password'].widget.attrs.update({
        'class': 'form-control form-control-lg',
        'placeholder': 'Your password',
        'autocomplete': 'current-password',
    })

    return render(request, 'login.html', {'form': form})


def logout_view(request):
    """End the user session."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')
