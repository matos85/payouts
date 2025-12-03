"""
Tests for payout service.
"""
from decimal import Decimal
from unittest.mock import patch, MagicMock
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from .models import Payout, PayoutStatus
from .tasks import process_payout


class PayoutModelTest(TestCase):
    """Tests for Payout model."""
    
    def setUp(self):
        self.payout_data = {
            'amount': Decimal('100.00'),
            'currency': 'USD',
            'recipient_details': 'Account: 1234567890, Bank: Test Bank',
            'description': 'Test payout'
        }
    
    def test_create_payout(self):
        """Test creating a payout."""
        payout = Payout.objects.create(**self.payout_data)
        self.assertEqual(payout.amount, Decimal('100.00'))
        self.assertEqual(payout.currency, 'USD')
        self.assertEqual(payout.status, PayoutStatus.PENDING)
        self.assertIsNotNone(payout.created_at)
        self.assertIsNotNone(payout.updated_at)


class PayoutAPITest(TestCase):
    """Tests for Payout API endpoints."""
    
    def setUp(self):
        self.client = APIClient()
        self.payout_data = {
            'amount': '100.00',
            'currency': 'USD',
            'recipient_details': 'Account: 1234567890, Bank: Test Bank',
            'description': 'Test payout'
        }
    
    def test_create_payout_success(self):
        """Test successful creation of a payout."""
        with patch('payouts.views.process_payout.delay') as mock_task:
            response = self.client.post(
                reverse('payout-list'),
                data=self.payout_data,
                format='json'
            )
            
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertIn('id', response.data)
            self.assertEqual(response.data['amount'], '100.00')
            self.assertEqual(response.data['currency'], 'USD')
            self.assertEqual(response.data['status'], PayoutStatus.PENDING)
            
            # Verify Celery task was called
            mock_task.assert_called_once()
            payout_id = response.data['id']
            mock_task.assert_called_with(payout_id)
    
    def test_create_payout_invalid_amount(self):
        """Test creating payout with invalid amount."""
        invalid_data = self.payout_data.copy()
        invalid_data['amount'] = '-10.00'
        
        response = self.client.post(
            reverse('payout-list'),
            data=invalid_data,
            format='json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_create_payout_invalid_currency(self):
        """Test creating payout with invalid currency."""
        invalid_data = self.payout_data.copy()
        invalid_data['currency'] = 'US'
        
        response = self.client.post(
            reverse('payout-list'),
            data=invalid_data,
            format='json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_create_payout_empty_recipient(self):
        """Test creating payout with empty recipient details."""
        invalid_data = self.payout_data.copy()
        invalid_data['recipient_details'] = ''
        
        response = self.client.post(
            reverse('payout-list'),
            data=invalid_data,
            format='json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_get_payout_list(self):
        """Test retrieving list of payouts."""
        Payout.objects.create(**{
            'amount': Decimal('100.00'),
            'currency': 'USD',
            'recipient_details': 'Account: 1234567890',
        })
        
        response = self.client.get(reverse('payout-list'))
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_get_payout_detail(self):
        """Test retrieving a specific payout."""
        payout = Payout.objects.create(**{
            'amount': Decimal('100.00'),
            'currency': 'USD',
            'recipient_details': 'Account: 1234567890',
        })
        
        response = self.client.get(reverse('payout-detail', kwargs={'pk': payout.id}))
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], payout.id)
        self.assertEqual(response.data['amount'], '100.00')
    
    def test_update_payout_status(self):
        """Test updating payout status."""
        payout = Payout.objects.create(**{
            'amount': Decimal('100.00'),
            'currency': 'USD',
            'recipient_details': 'Account: 1234567890',
        })
        
        response = self.client.patch(
            reverse('payout-detail', kwargs={'pk': payout.id}),
            data={'status': PayoutStatus.COMPLETED},
            format='json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        payout.refresh_from_db()
        self.assertEqual(payout.status, PayoutStatus.COMPLETED)
    
    def test_delete_payout(self):
        """Test deleting a payout."""
        payout = Payout.objects.create(**{
            'amount': Decimal('100.00'),
            'currency': 'USD',
            'recipient_details': 'Account: 1234567890',
        })
        
        response = self.client.delete(reverse('payout-detail', kwargs={'pk': payout.id}))
        
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Payout.objects.filter(id=payout.id).exists())


class PayoutTaskTest(TestCase):
    """Tests for Celery tasks."""
    
    def setUp(self):
        self.payout = Payout.objects.create(
            amount=Decimal('100.00'),
            currency='USD',
            recipient_details='Account: 1234567890, Bank: Test Bank',
        )
    
    def test_process_payout_task(self):
        """Test that process_payout task works correctly."""
        # Initially status should be PENDING
        self.assertEqual(self.payout.status, PayoutStatus.PENDING)
        
        # Execute task synchronously for testing
        result = process_payout(self.payout.id)
        
        # Refresh from database
        self.payout.refresh_from_db()
        
        # Status should be changed to COMPLETED or PROCESSING
        self.assertIn(self.payout.status, [PayoutStatus.PROCESSING, PayoutStatus.COMPLETED, PayoutStatus.FAILED])
        self.assertIsNotNone(result)
        self.assertEqual(result['payout_id'], self.payout.id)
    
    def test_process_payout_task_not_found(self):
        """Test task handling when payout doesn't exist."""
        result = process_payout(99999)
        self.assertIn('error', result)

