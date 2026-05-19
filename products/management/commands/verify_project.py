"""
Run a quick smoke test on all main URLs and features.

Usage: python manage.py verify_project
"""

from django.core.management.base import BaseCommand
from django.test import Client
from django.contrib.auth.models import User
from django.urls import reverse

from products.models import Product
from cart.models import CartItem
from orders.models import Order


class Command(BaseCommand):
    help = 'Verify URLs, auth, cart, checkout, and orders'

    def handle(self, *args, **options):
        errors = []
        client = Client()
        product = Product.objects.first()

        pages = [
            ('home', reverse('home'), 200),
            ('login', reverse('login'), 200),
            ('register', reverse('register'), 200),
        ]
        for name, url, expected in pages:
            r = client.get(url)
            if r.status_code != expected:
                errors.append(f'{name}: expected {expected}, got {r.status_code}')

        if not product:
            errors.append('No products — run: python manage.py setup_store')
        else:
            r = client.get(reverse('product_detail', args=[product.pk]))
            if r.status_code != 200:
                errors.append(f'product_detail: got {r.status_code}')

        r = client.get(reverse('cart'))
        if r.status_code not in (302, 301):
            errors.append(f'cart (guest): expected redirect, got {r.status_code}')

        user, _ = User.objects.get_or_create(
            username='_verify_test_user',
            defaults={'email': 'test@test.com'},
        )
        user.set_password('testpass123')
        user.save()
        client.login(username='_verify_test_user', password='testpass123')

        for name, url in [('cart', reverse('cart')), ('checkout', reverse('checkout')),
                          ('order_history', reverse('order_history'))]:
            r = client.get(url)
            if r.status_code != 200 and not (name == 'checkout' and r.status_code == 302):
                if name == 'checkout' and r.status_code == 302:
                    pass
                elif name == 'checkout' and not CartItem.objects.filter(user=user).exists():
                    pass  # empty cart redirects
                else:
                    errors.append(f'{name}: got {r.status_code}')

        if product:
            CartItem.objects.filter(user=user, product=product).delete()
            client.post(reverse('add_to_cart', args=[product.pk]), {'next': reverse('cart')})

            r = client.get(reverse('checkout'))
            if r.status_code != 200:
                errors.append(f'checkout (with items): got {r.status_code}')

            orders_before = Order.objects.filter(user=user).count()
            r = client.post(reverse('checkout'), {
                'full_name': 'Test User',
                'phone': '01114052908',
                'address': '123 Test Street',
                'city': 'Cairo',
                'notes': 'Verify test',
                'payment_method': 'cod',
            })
            if r.status_code not in (302, 301):
                errors.append(f'place order: got {r.status_code}')
            elif Order.objects.filter(user=user).count() <= orders_before:
                errors.append('place order: order not created')
            elif CartItem.objects.filter(user=user).exists():
                errors.append('place order: cart not cleared')
            else:
                order = Order.objects.filter(user=user).latest('pk')
                if 'wa.me' not in order.get_whatsapp_url():
                    errors.append('whatsapp url invalid')
                r = client.get(reverse('order_success', args=[order.pk]))
                if r.status_code != 200:
                    errors.append(f'order_success: got {r.status_code}')

        admin = User.objects.filter(username='admin').first()
        if not admin or not admin.is_superuser:
            errors.append('Admin missing — run: python manage.py setup_store')

        Order.objects.filter(user=user).delete()
        CartItem.objects.filter(user=user).delete()
        user.delete()

        if errors:
            self.stdout.write(self.style.ERROR('Verification FAILED:'))
            for e in errors:
                self.stdout.write(f'  - {e}')
            raise SystemExit(1)

        self.stdout.write(self.style.SUCCESS('All verification checks passed.'))
