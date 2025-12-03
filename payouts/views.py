"""
Views for payout service.
"""
from rest_framework import viewsets, status
from rest_framework.response import Response
from .models import Payout
from .serializers import PayoutSerializer, PayoutUpdateSerializer
from .tasks import process_payout


class PayoutViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing payout requests.
    
    Provides CRUD operations:
    - GET /api/payouts/ - list all payouts
    - GET /api/payouts/{id}/ - retrieve a specific payout
    - POST /api/payouts/ - create a new payout (triggers async processing)
    - PATCH /api/payouts/{id}/ - partially update a payout
    - DELETE /api/payouts/{id}/ - delete a payout
    """
    queryset = Payout.objects.all()
    serializer_class = PayoutSerializer

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action in ['update', 'partial_update']:
            return PayoutUpdateSerializer
        return PayoutSerializer

    def create(self, request, *args, **kwargs):
        """
        Create a new payout and trigger async processing.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payout = serializer.save()
        
        # Trigger async processing
        process_payout.delay(payout.id)
        
        headers = self.get_success_headers(serializer.data)
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
            headers=headers
        )

    def destroy(self, request, *args, **kwargs):
        """
        Delete a payout.
        """
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response(status=status.HTTP_204_NO_CONTENT)

