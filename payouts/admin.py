"""
Admin configuration for payouts app.
"""
from django.contrib import admin
from .models import Payout


@admin.register(Payout)
class PayoutAdmin(admin.ModelAdmin):
    list_display = ['id', 'amount', 'currency', 'status', 'created_at', 'updated_at']
    list_filter = ['status', 'currency', 'created_at']
    search_fields = ['id', 'recipient_details', 'description']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('amount', 'currency', 'status')
        }),
        ('Recipient', {
            'fields': ('recipient_details',)
        }),
        ('Additional', {
            'fields': ('description',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

