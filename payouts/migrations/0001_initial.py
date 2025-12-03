"""
Initial migration for payouts app.
"""
from django.db import migrations, models
import django.core.validators
from decimal import Decimal


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Payout',
            fields=[
                (
                    'id',
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name='ID',
                    ),
                ),
                (
                    'amount',
                    models.DecimalField(
                        decimal_places=2,
                        max_digits=15,
                        validators=[django.core.validators.MinValueValidator(Decimal('0.01'))],
                        help_text='Amount to be paid out (must be positive)',
                    ),
                ),
                (
                    'currency',
                    models.CharField(
                        max_length=3,
                        help_text='ISO 4217 currency code (e.g., USD, EUR, RUB)',
                    ),
                ),
                (
                    'recipient_details',
                    models.TextField(
                        max_length=1000,
                        help_text='Payment recipient information (account number, card details, etc.)',
                    ),
                ),
                (
                    'status',
                    models.CharField(
                        max_length=20,
                        choices=[
                            ('pending', 'Pending'),
                            ('processing', 'Processing'),
                            ('completed', 'Completed'),
                            ('failed', 'Failed'),
                            ('cancelled', 'Cancelled'),
                        ],
                        default='pending',
                        help_text='Current status of the payout request',
                    ),
                ),
                (
                    'description',
                    models.TextField(
                        max_length=500,
                        blank=True,
                        null=True,
                        help_text='Optional description or comment',
                    ),
                ),
                (
                    'created_at',
                    models.DateTimeField(auto_now_add=True),
                ),
                (
                    'updated_at',
                    models.DateTimeField(auto_now=True),
                ),
            ],
            options={
                'ordering': ['-created_at'],
                'verbose_name': 'Payout',
                'verbose_name_plural': 'Payouts',
            },
        ),
    ]


