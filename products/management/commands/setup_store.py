"""
Management command: admin user + demo products with generated shoe images.

Usage:
    python manage.py setup_store
    python manage.py setup_store --reset-products
    python manage.py setup_store --reset-products --with-demo-users
"""

import io
import math
import random
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.db import transaction

from products.models import Product
from cart.models import CartItem

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = None

ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin12345'
ADMIN_EMAIL = 'admin@shoestore.com'

# Demo catalog — delete anytime via admin or --reset-products
DEMO_PRODUCTS = [
    {'title': 'Nike Air Runner Pro', 'description': 'Premium running shoes with React foam cushioning and breathable Flyknit upper.', 'price': Decimal('129.99'), 'category': 'running', 'is_featured': True, 'color1': (102, 126, 234), 'color2': (118, 75, 162)},
    {'title': 'Adidas Sprint Elite', 'description': 'Lightweight speed trainers for race day with carbon plate technology.', 'price': Decimal('159.99'), 'category': 'running', 'is_featured': True, 'color1': (0, 0, 0), 'color2': (255, 255, 255)},
    {'title': 'Puma Velocity X', 'description': 'Daily trainers with soft midsole and durable rubber outsole.', 'price': Decimal('99.99'), 'category': 'running', 'is_featured': False, 'color1': (255, 100, 50), 'color2': (30, 30, 30)},
    {'title': 'Urban Walk Classic', 'description': 'Timeless casual sneakers for everyday city style and comfort.', 'price': Decimal('89.99'), 'category': 'casual', 'is_featured': True, 'color1': (240, 147, 251), 'color2': (245, 87, 108)},
    {'title': 'Street Style Low', 'description': 'Minimal white leather lows — pairs with everything in your wardrobe.', 'price': Decimal('79.99'), 'category': 'casual', 'is_featured': False, 'color1': (250, 250, 252), 'color2': (200, 200, 210)},
    {'title': 'Retro High Top', 'description': '80s-inspired high tops with padded collar and vintage color blocking.', 'price': Decimal('109.99'), 'category': 'casual', 'is_featured': True, 'color1': (220, 38, 38), 'color2': (255, 255, 255)},
    {'title': 'Court Master 360', 'description': 'Basketball shoes with ankle support and herringbone traction pattern.', 'price': Decimal('139.99'), 'category': 'sports', 'is_featured': True, 'color1': (79, 172, 254), 'color2': (0, 100, 200)},
    {'title': 'Train Flex Pro', 'description': 'Cross-training shoes for gym, HIIT, and functional fitness workouts.', 'price': Decimal('119.99'), 'category': 'sports', 'is_featured': False, 'color1': (0, 200, 150), 'color2': (0, 80, 60)},
    {'title': 'Tennis Ace Pro', 'description': 'Clay and hard court tennis shoes with lateral stability and grip.', 'price': Decimal('124.99'), 'category': 'sports', 'is_featured': False, 'color1': (50, 205, 50), 'color2': (255, 255, 255)},
    {'title': 'Winter Trek Boot', 'description': 'Waterproof hiking boots with Gore-Tex lining and Vibram sole.', 'price': Decimal('189.99'), 'category': 'boots', 'is_featured': True, 'color1': (101, 67, 33), 'color2': (60, 40, 20)},
    {'title': 'Rugged Hike Max', 'description': 'Heavy-duty boots for mountain trails with steel shank support.', 'price': Decimal('199.99'), 'category': 'boots', 'is_featured': False, 'color1': (80, 80, 80), 'color2': (40, 40, 40)},
    {'title': 'Chelsea Classic', 'description': 'Slip-on leather Chelsea boots for smart casual occasions.', 'price': Decimal('149.99'), 'category': 'boots', 'is_featured': False, 'color1': (30, 30, 30), 'color2': (80, 50, 30)},
    {'title': 'Beach Breeze Sandal', 'description': 'Comfort sandals with arch support and adjustable straps.', 'price': Decimal('49.99'), 'category': 'sandals', 'is_featured': False, 'color1': (250, 180, 120), 'color2': (255, 220, 180)},
    {'title': 'Coastal Slide', 'description': 'Soft footbed slides for pool, beach, and home relaxation.', 'price': Decimal('39.99'), 'category': 'sandals', 'is_featured': False, 'color1': (100, 180, 255), 'color2': (255, 255, 255)},
    {'title': 'Sport Sandal Trek', 'description': 'Outdoor adventure sandals with toe protection and grip sole.', 'price': Decimal('69.99'), 'category': 'sandals', 'is_featured': True, 'color1': (50, 120, 80), 'color2': (30, 80, 50)},
    {'title': 'Metro Runner Lite', 'description': 'Budget-friendly daily runners for beginners and light jogging.', 'price': Decimal('69.99'), 'category': 'running', 'is_featured': False, 'color1': (48, 129, 237), 'color2': (100, 180, 255)},
    {'title': 'Cloud Step Max', 'description': 'Maximum cushioning walking shoes for all-day standing comfort.', 'price': Decimal('114.99'), 'category': 'casual', 'is_featured': False, 'color1': (180, 160, 255), 'color2': (120, 100, 200)},
    {'title': 'Pro Strike Football', 'description': 'Firm ground football boots with stud configuration for agility.', 'price': Decimal('134.99'), 'category': 'sports', 'is_featured': True, 'color1': (255, 215, 0), 'color2': (0, 0, 0)},
]


def _lerp_color(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def make_shoe_product_image(title, category, color1, color2):
    """Generate a styled product image with gradient background and shoe shape."""
    if Image is None:
        return None

    w, h = 640, 640
    img = Image.new('RGB', (w, h), (248, 250, 252))
    draw = ImageDraw.Draw(img)

    # Gradient background
    for y in range(h):
        t = y / h
        col = _lerp_color(color1, color2, t)
        draw.line([(0, y), (w, y)], fill=col)

    # Soft overlay circle
    draw.ellipse([80, 80, w - 80, h - 80], fill=(255, 255, 255, 30) if False else None)
    overlay = Image.new('RGBA', (w, h), (255, 255, 255, 0))
    od = ImageDraw.Draw(overlay)
    od.ellipse([100, 100, w - 100, h - 100], fill=(255, 255, 255, 40))
    img = Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')
    draw = ImageDraw.Draw(img)

    cx, cy = w // 2, h // 2 + 30

    # Shoe shape varies by category
    if category in ('sandals',):
        draw.rounded_rectangle([cx - 160, cy - 20, cx + 160, cy + 40], radius=15, fill=(50, 50, 55))
        draw.rounded_rectangle([cx - 140, cy - 60, cx + 140, cy + 10], radius=20, fill=(70, 70, 80))
    elif category == 'boots':
        draw.rounded_rectangle([cx - 130, cy + 10, cx + 130, cy + 55], radius=12, fill=(40, 40, 45))
        draw.rounded_rectangle([cx - 100, cy - 90, cx + 80, cy + 20], radius=25, fill=(60, 60, 70))
        draw.rectangle([cx + 60, cy - 120, cx + 95, cy - 30], fill=(60, 60, 70))
    else:
        # Sneaker shape
        draw.ellipse([cx - 170, cy - 30, cx + 170, cy + 50], fill=(35, 35, 40))
        draw.rounded_rectangle([cx - 150, cy - 70, cx + 120, cy + 10], radius=35, fill=(90, 90, 100))
        draw.ellipse([cx - 80, cy - 85, cx + 40, cy - 35], fill=(120, 120, 135))
        draw.ellipse([cx + 60, cy - 15, cx + 130, cy + 25], fill=(255, 255, 255))

    # Category badge
    cat_label = category.upper()[:8]
    draw.rounded_rectangle([40, 40, 40 + len(cat_label) * 14 + 20, 78], radius=8, fill=(0, 0, 0, 180) if False else (20, 20, 30))
    draw.rounded_rectangle([40, 40, 40 + len(cat_label) * 12 + 24, 76], radius=8, fill=(20, 20, 30))
    draw.text((52, 48), cat_label, fill=(255, 255, 255))

    # Title
    short = title[:22] + ('…' if len(title) > 22 else '')
    draw.rounded_rectangle([40, h - 100, w - 40, h - 40], radius=12, fill=(255, 255, 255))
    draw.text((56, h - 82), short, fill=(15, 23, 42))
    draw.text((56, h - 58), 'ShoeStore Demo', fill=(100, 116, 139))

    buffer = io.BytesIO()
    img.save(buffer, format='JPEG', quality=90)
    buffer.seek(0)
    safe_name = ''.join(c if c.isalnum() else '_' for c in title.lower())[:50] + '.jpg'
    return ContentFile(buffer.read(), name=safe_name)


class Command(BaseCommand):
    help = 'Create admin user, demo products with images, optional demo customers'

    def add_arguments(self, parser):
        parser.add_argument('--reset-products', action='store_true')
        parser.add_argument('--with-demo-users', action='store_true')

    @transaction.atomic
    def handle(self, *args, **options):
        self._create_admin_user()
        self._load_demo_products(reset=options['reset_products'])
        if options['with_demo_users']:
            self._create_demo_users_and_carts()
        self.stdout.write(self.style.SUCCESS('Store setup complete!'))

    def _create_admin_user(self):
        user, created = User.objects.get_or_create(
            username=ADMIN_USERNAME,
            defaults={'email': ADMIN_EMAIL, 'is_staff': True, 'is_superuser': True},
        )
        user.set_password(ADMIN_PASSWORD)
        user.is_staff = True
        user.is_superuser = True
        user.email = ADMIN_EMAIL
        user.save()
        self.stdout.write(self.style.SUCCESS(
            f'Admin: username="{ADMIN_USERNAME}" password="{ADMIN_PASSWORD}"'
        ))

    def _load_demo_products(self, reset=False):
        if Product.objects.exists():
            if reset:
                n = Product.objects.count()
                Product.objects.all().delete()
                self.stdout.write(f'Deleted {n} product(s).')
            else:
                self.stdout.write(
                    f'Skipping products ({Product.objects.count()} exist). Use --reset-products to reload.'
                )
                return

        for item in DEMO_PRODUCTS:
            data = item.copy()
            c1 = data.pop('color1')
            c2 = data.pop('color2')
            product = Product(**data)
            img = make_shoe_product_image(product.title, product.category, c1, c2)
            if img:
                product.image.save(img.name, img, save=False)
            product.save()
            self.stdout.write(f'  + {product.title}')

        self.stdout.write(self.style.SUCCESS(f'Created {len(DEMO_PRODUCTS)} demo products with images.'))

    def _create_demo_users_and_carts(self):
        for i in range(1, 4):
            username = f'customer{i}'
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'email': f'{username}@demo.com'},
            )
            if created:
                user.set_password('demo12345')
                user.save()
                self.stdout.write(f'  + user {username} / demo12345')

        products = list(Product.objects.all()[:6])
        admin = User.objects.filter(username=ADMIN_USERNAME).first()
        if admin and products:
            CartItem.objects.filter(user=admin).delete()
            for p in products[:3]:
                CartItem.objects.get_or_create(user=admin, product=p, defaults={'quantity': random.randint(1, 2)})
            self.stdout.write('  + sample cart items for admin')
