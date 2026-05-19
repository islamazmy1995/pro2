"""
Product views: list, detail, CRUD, search, sort, and category filter.
Landing page shows featured products, stats, and rich UI sections.
"""

from datetime import timedelta

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.shortcuts import get_object_or_404, redirect, render
from django.conf import settings
from django.utils import timezone

from .forms import ProductForm
from .models import Product

VALID_CATEGORIES = {choice[0] for choice in Product.CATEGORY_CHOICES}


@staff_member_required
def add_product(request):
    """Create a new product (staff only)."""
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product added successfully!')
            return redirect('home')
    else:
        form = ProductForm()
    return render(request, 'add_product.html', {'form': form})


@staff_member_required
def update_product(request, pk):
    """Edit an existing product (staff only)."""
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('product_detail', pk=product.pk)
    else:
        form = ProductForm(instance=product)
    return render(request, 'update_product.html', {'form': form, 'product': product})


@staff_member_required
def delete_product(request, pk):
    """Confirm and delete a product (staff only)."""
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted successfully!')
        return redirect('home')
    return render(request, 'delete_product.html', {'product': product})


def home(request):
    """
    Landing page + product catalog.
    Supports: ?q= search, ?category= filter, ?sort= ordering, ?page= pagination.
    """
    all_products = Product.objects.all()
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()
    sort = request.GET.get('sort', 'newest')

    # Ignore invalid category values from the URL
    if category and category not in VALID_CATEGORIES:
        category = ''
        messages.warning(request, 'Invalid category filter was ignored.')

    products = all_products

    if query:
        products = products.filter(Q(title__icontains=query) | Q(description__icontains=query))

    if category:
        products = products.filter(category=category)

    if sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    elif sort == 'name':
        products = products.order_by('title')
    else:
        products = products.order_by('-created_at')

    show_landing = not query and not category and not request.GET.get('page')

    featured_products = list(
        all_products.filter(is_featured=True).order_by('-created_at')[:4]
    )
    if len(featured_products) < 4:
        ids = [p.pk for p in featured_products]
        extra = all_products.exclude(pk__in=ids).order_by('-created_at')[: 4 - len(featured_products)]
        featured_products = featured_products + list(extra)

    thirty_days_ago = timezone.now() - timedelta(days=30)
    new_arrivals = all_products.filter(created_at__gte=thirty_days_ago).order_by('-created_at')[:4]
    if not new_arrivals and all_products.exists():
        new_arrivals = all_products.order_by('-created_at')[:4]

    category_counts = (
        all_products.values('category')
        .annotate(count=Count('id'))
        .order_by('category')
    )

    paginator = Paginator(products, settings.PRODUCTS_PER_PAGE)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'products': page_obj,
        'query': query,
        'category': category,
        'sort': sort,
        'show_landing': show_landing,
        'featured_products': featured_products,
        'new_arrivals': new_arrivals,
        'total_products': all_products.count(),
        'category_counts': category_counts,
        'category_choices': Product.CATEGORY_CHOICES,
    }
    return render(request, 'home.html', context)


def product_detail(request, pk):
    """Single product details page."""
    product = get_object_or_404(Product, pk=pk)
    related = Product.objects.filter(category=product.category).exclude(pk=pk)[:4]
    return render(request, 'product_details.html', {'product': product, 'related_products': related})
