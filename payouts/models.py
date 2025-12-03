"""
Models for payout service.
"""
from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class PayoutStatus(models.TextChoices):
    """Status choices for payout requests."""
    PENDING = 'pending', 'Pending'
    PROCESSING = 'processing', 'Processing'
    COMPLETED = 'completed', 'Completed'
    FAILED = 'failed', 'Failed'
    CANCELLED = 'cancelled', 'Cancelled'


class Payout(models.Model):
    """
    Model representing a payout request.
    
    Fields:
        - amount: Positive decimal amount to be paid out
        - currency: ISO currency code (e.g., USD, EUR, RUB)
        - recipient_details: Payment recipient information (account, card, etc.)
        - status: Current status of the payout request
        - description: Optional description or comment
        - created_at: Timestamp when the payout was created
        - updated_at: Timestamp when the payout was last updated
    """
    amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        help_text='Amount to be paid out (must be positive)'
    )
    currency = models.CharField(
        max_length=3,
        help_text='ISO 4217 currency code (e.g., USD, EUR, RUB)'
    )
    recipient_details = models.TextField(
        max_length=1000,
        help_text='Payment recipient information (account number, card details, etc.)'
    )
    status = models.CharField(
        max_length=20,
        choices=PayoutStatus.choices,
        default=PayoutStatus.PENDING,
        help_text='Current status of the payout request'
    )
    description = models.TextField(
        max_length=500,
        blank=True,
        null=True,
        help_text='Optional description or comment'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Payout'
        verbose_name_plural = 'Payouts'

    def __str__(self):
        return f'Payout #{self.id} - {self.amount} {self.currency} ({self.status})'

