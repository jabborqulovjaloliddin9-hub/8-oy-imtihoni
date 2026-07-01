from rest_framework import viewsets, permissions, generics
from .models import Account, Transfer
from .serializers import AccountSerializer, TransferSerializer

class AccountViewSet(viewsets.ModelViewSet):
    serializer_class = AccountSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Account.objects.filter(user=self.request.user)

class TransferListCreateView(generics.ListCreateAPIView):
    serializer_class = TransferSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Transfer.objects.filter(user=self.request.user).order_by('-created_at')
