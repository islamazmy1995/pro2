"""
Root URL configuration.
Includes products, users, cart apps and serves media files in development.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Customize Django admin panel branding
admin.site.site_header = 'Shoe Store Administration'
admin.site.site_title = 'Shoe Store Admin'
admin.site.index_title = 'Admin Dashboard'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('products.urls')),
    path('users/', include('users.urls')),
    path('cart/', include('cart.urls')),
    path('orders/', include('orders.urls')),
]

# Serve uploaded images during development (DEBUG=True)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
