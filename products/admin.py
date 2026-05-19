"""
Django admin configuration for products — with image previews.
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'image_thumbnail',
        'title',
        'price',
        'category',
        'is_featured',
        'created_at',
    )
    list_display_links = ('title',)
    list_editable = ('is_featured',)
    list_filter = ('category', 'is_featured', 'created_at')
    search_fields = ('title', 'description')
    ordering = ('-created_at',)
    list_per_page = 15
    readonly_fields = ('created_at', 'image_preview')
    date_hierarchy = 'created_at'

    fieldsets = (
        ('معلومات المنتج', {
            'fields': ('title', 'description', 'category', 'price'),
        }),
        ('العرض والصورة', {
            'fields': ('image', 'image_preview', 'is_featured'),
        }),
        ('بيانات إضافية', {
            'fields': ('created_at',),
            'classes': ('collapse',),
        }),
    )

    @admin.display(description='صورة')
    def image_thumbnail(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" alt="{}" class="admin-product-thumb">',
                obj.image.url,
                obj.title,
            )
        return format_html('<span style="color:#94a3b8;">بدون صورة</span>')

    @admin.display(description='معاينة الصورة')
    def image_preview(self, obj):
        if obj and obj.image:
            return format_html(
                '<img src="{}" alt="{}" class="admin-image-preview">',
                obj.image.url,
                obj.title,
            )
        return 'ارفع صورة لعرض المعاينة هنا'
