"""
Celery tasks for payout service.
"""
import logging
from celery import shared_task
from django.utils import timezone
from .models import Payout, PayoutStatus

logger = logging.getLogger(__name__)


@shared_task
def process_payout(payout_id):
    """
    Asynchronously process a payout request.
    
    This task:
    1. Retrieves the payout by ID
    2. Changes status to PROCESSING
    3. Simulates processing (validation, external API call, etc.)
    4. Updates status to COMPLETED or FAILED based on result
    
    Args:
        payout_id: ID of the payout to process
    """
    try:
        payout = Payout.objects.get(id=payout_id)
        logger.info(f'Starting processing of payout #{payout_id}')
        
        # Update status to PROCESSING
        payout.status = PayoutStatus.PROCESSING
        payout.save(update_fields=['status', 'updated_at'])
        
        # Simulate processing logic
        # In a real scenario, this would:
        # - Validate recipient details
        # - Check account balance
        # - Call external payment gateway API
        # - Handle responses and errors
        
        # Simulate processing delay
        import time
        time.sleep(2)  # Simulate API call delay
        
        # Simulate validation checks
        # For demo purposes, we'll mark as completed if amount is reasonable
        # In production, this would be actual validation logic
        if payout.amount > 0 and len(payout.recipient_details) > 0:
            payout.status = PayoutStatus.COMPLETED
            logger.info(f'Payout #{payout_id} processed successfully')
        else:
            payout.status = PayoutStatus.FAILED
            logger.warning(f'Payout #{payout_id} failed validation')
        
        payout.save(update_fields=['status', 'updated_at'])
        
        return {
            'payout_id': payout_id,
            'status': payout.status,
            'processed_at': timezone.now().isoformat()
        }
        
    except Payout.DoesNotExist:
        logger.error(f'Payout #{payout_id} not found')
        return {
            'payout_id': payout_id,
            'error': 'Payout not found'
        }
    except Exception as e:
        logger.error(f'Error processing payout #{payout_id}: {str(e)}')
        try:
            payout = Payout.objects.get(id=payout_id)
            payout.status = PayoutStatus.FAILED
            payout.save(update_fields=['status', 'updated_at'])
        except Payout.DoesNotExist:
            pass
        
        return {
            'payout_id': payout_id,
            'error': str(e)
        }

