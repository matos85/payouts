"""
Serializers for payout service.
"""
from rest_framework import serializers
from .models import Payout, PayoutStatus


class PayoutSerializer(serializers.ModelSerializer):
    """Serializer for Payout model."""
    
    class Meta:
        model = Payout
        fields = [
            'id',
            'amount',
            'currency',
            'recipient_details',
            'status',
            'description',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'status', 'created_at', 'updated_at']

    def validate_amount(self, value):
        """Validate that amount is positive."""
        if value <= 0:
            raise serializers.ValidationError("Amount must be positive.")
        return value

    def validate_currency(self, value):
        """Validate currency code format."""
        if not value or len(value) != 3:
            raise serializers.ValidationError("Currency must be a 3-letter ISO code (e.g., USD, EUR, RUB).")
        return value.upper()

    def validate_recipient_details(self, value):
        """Validate recipient details."""
        if not value or len(value.strip()) == 0:
            raise serializers.ValidationError("Recipient details cannot be empty.")
        if len(value) > 1000:
            raise serializers.ValidationError("Recipient details cannot exceed 1000 characters.")
        return value.strip()

    def validate_description(self, value):
        """Validate description if provided."""
        if value and len(value) > 500:
            raise serializers.ValidationError("Description cannot exceed 500 characters.")
        return value


class PayoutUpdateSerializer(serializers.ModelSerializer):
    """Serializer for partial updates of Payout model."""
    
    class Meta:
        model = Payout
        fields = [
            'id',
            'amount',
            'currency',
            'recipient_details',
            'status',
            'description',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate_amount(self, value):
        """Validate that amount is positive."""
        if value is not None and value <= 0:
            raise serializers.ValidationError("Amount must be positive.")
        return value

    def validate_currency(self, value):
        """Validate currency code format."""
        if value is not None:
            if len(value) != 3:
                raise serializers.ValidationError("Currency must be a 3-letter ISO code (e.g., USD, EUR, RUB).")
            return value.upper()
        return value

    def validate_recipient_details(self, value):
        """Validate recipient details."""
        if value is not None:
            if len(value.strip()) == 0:
                raise serializers.ValidationError("Recipient details cannot be empty.")
            if len(value) > 1000:
                raise serializers.ValidationError("Recipient details cannot exceed 1000 characters.")
            return value.strip()
        return value

    def validate_description(self, value):
        """Validate description if provided."""
        if value and len(value) > 500:
            raise serializers.ValidationError("Description cannot exceed 500 characters.")
        return value

    def validate_status(self, value):
        """Validate status value."""
        if value not in [choice[0] for choice in PayoutStatus.choices]:
            raise serializers.ValidationError(f"Invalid status. Must be one of: {', '.join([c[0] for c in PayoutStatus.choices])}")
        return value

