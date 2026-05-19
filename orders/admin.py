"""
Professional order management in Django admin.
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'quantity', 'price', 'line_total_display')
    can_delete = False

    @admin.display(description='Line total')
    def line_total_display(self, obj):
        return f'${obj.line_total}'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'full_name',
        'phone',
        'city',
        'total_price',
        'status',
        'payment_method',
        'created_at',
        'whatsapp_link',
    )
    list_filter = ('status', 'payment_method', 'city', 'created_at')
    search_fields = ('full_name', 'phone', 'address', 'user__username')
    list_editable = ('status',)
    readonly_fields = (
        'user',
        'total_price',
        'created_at',
        'whatsapp_preview',
        'items_summary_display',
    )
    inlines = [OrderItemInline]
    date_hierarchy = 'created_at'
    list_per_page = 25

    fieldsets = (
        ('Customer', {
            'fields': ('user', 'full_name', 'phone'),
        }),
        ('Shipping', {
            'fields': ('address', 'city', 'notes'),
        }),
        ('Order', {
            'fields': ('total_price', 'status', 'payment_method', 'created_at'),
        }),
        ('WhatsApp', {
            'fields': ('items_summary_display', 'whatsapp_preview'),
            'classes': ('collapse',),
        }),
    )

    @admin.display(description='WhatsApp')
    def whatsapp_link(self, obj):
        url = obj.get_whatsapp_url()
        return format_html(
            '<a href="{}" target="_blank" style="font-weight:bold;color:#25D366;">'
            'Send on WhatsApp</a>',
            url,
        )

    @admin.display(description='WhatsApp message preview')
    def whatsapp_preview(self, obj):
        if not obj.pk:
            return 'Save order first.'
        return format_html(
            '<pre style="white-space:pre-wrap;max-width:600px;">{}</pre>',
            obj.build_whatsapp_message(),
        )

    @admin.display(description='Products summary')
    def items_summary_display(self, obj):
        if not obj.pk:
            return '—'
        return format_html('<pre>{}</pre>', obj.get_items_summary())


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'quantity', 'price', 'line_total')
    list_select_related = ('order', 'product')
