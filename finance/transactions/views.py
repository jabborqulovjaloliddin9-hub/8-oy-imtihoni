from rest_framework import viewsets, permissions, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
from django.db.models import Sum, Q
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from decimal import Decimal

from .models import Category, Transaction
from .serializers import CategorySerializer, TransactionWriteSerializer, TransactionReadSerializer

class CategoryViewSet(viewsets.ModelViewSet):
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['type']
    search_fields = ['name']

    def get_queryset(self):
        user = self.request.user
        return Category.objects.filter(Q(user=user) | Q(user__isnull=True))

class CategoryUpdateView(generics.UpdateAPIView):
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)

class TransactionViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user).order_by('-date', '-created_at')

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return TransactionReadSerializer
        return TransactionWriteSerializer

class IncomeTransactionViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user, type='INCOME').order_by('-date', '-created_at')

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return TransactionReadSerializer
        return TransactionWriteSerializer

class ExpenseTransactionViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user, type='EXPENSE').order_by('-date', '-created_at')

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return TransactionReadSerializer
        return TransactionWriteSerializer

class TransactionCreateListView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user).order_by('-date', '-created_at')

    def get_serializer_class(self):
        if self.request and self.request.method in permissions.SAFE_METHODS:
            return TransactionReadSerializer
        return TransactionWriteSerializer

class TransactionDeleteDetailUpdateView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.request and self.request.method in permissions.SAFE_METHODS:
            return TransactionReadSerializer
        return TransactionWriteSerializer

class TransactionHistoryView(generics.ListAPIView):
    serializer_class = TransactionReadSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        time_period = self.kwargs.get('time_period', 'month').lower()
        today = timezone.localdate()

        if time_period == 'day':
            start_date = today
        elif time_period == 'week':
            start_date = today - timedelta(days=7)
        elif time_period == 'month':
            start_date = today - timedelta(days=30)
        else:
            start_date = today - timedelta(days=30)

        return Transaction.objects.filter(user=user, date__gte=start_date).order_by('-date', '-created_at')

class ReportSummaryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        period = request.query_params.get('period', 'month').lower()
        today = timezone.localdate()

        if period == 'day':
            start_date = today
            end_date = today
        elif period == 'week':
            start_date = today - timedelta(days=7)
            end_date = today
        elif period == 'month':
            start_date = today - timedelta(days=30)
            end_date = today
        elif period == 'custom':
            start_date_str = request.query_params.get('start_date')
            end_date_str = request.query_params.get('end_date')
            try:
                start_date = timezone.datetime.strptime(start_date_str, "%Y-%m-%d").date() if start_date_str else today - timedelta(days=30)
                end_date = timezone.datetime.strptime(end_date_str, "%Y-%m-%d").date() if end_date_str else today
            except (ValueError, TypeError):
                start_date = today - timedelta(days=30)
                end_date = today

            if start_date > end_date:
                from rest_framework.exceptions import ValidationError
                raise ValidationError({"start_date": "Boshlanish sanasi (start_date) tugash sanasidan (end_date) keyin bo'lishi mumkin emas."})
        else:
            start_date = today - timedelta(days=30)
            end_date = today

        user_tx = Transaction.objects.filter(user=user, date__range=[start_date, end_date])
        income_tx = user_tx.filter(type='INCOME')
        expense_tx = user_tx.filter(type='EXPENSE')

        total_income = income_tx.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
        total_expense = expense_tx.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
        net_balance = total_income - total_expense

        income_by_category = income_tx.values(
            'category__id', 'category__name', 'category__icon'
        ).annotate(total=Sum('amount')).order_by('-total')

        income_breakdown = []
        for item in income_by_category:
            amount = item['total'] or Decimal('0.00')
            percentage = (float(amount) / float(total_income) * 100) if total_income > 0 else 0
            income_breakdown.append({
                "category_id": item['category__id'],
                "category_name": item['category__name'],
                "category_icon": item['category__icon'],
                "amount": float(amount),
                "percentage": round(percentage, 2)
            })

        expense_by_category = expense_tx.values(
            'category__id', 'category__name', 'category__icon'
        ).annotate(total=Sum('amount')).order_by('-total')

        expense_breakdown = []
        for item in expense_by_category:
            amount = item['total'] or Decimal('0.00')
            percentage = (float(amount) / float(total_expense) * 100) if total_expense > 0 else 0
            expense_breakdown.append({
                "category_id": item['category__id'],
                "category_name": item['category__name'],
                "category_icon": item['category__icon'],
                "amount": float(amount),
                "percentage": round(percentage, 2)
            })

        currencies = ['UZS', 'USD', 'EUR', 'RUB']
        currency_summary = {}

        for curr in currencies:
            curr_income = income_tx.filter(original_currency=curr).aggregate(total=Sum('original_amount'))['total'] or Decimal('0.00')
            curr_expense = expense_tx.filter(original_currency=curr).aggregate(total=Sum('original_amount'))['total'] or Decimal('0.00')
            
            curr_income_uzs = income_tx.filter(original_currency=curr).aggregate(total_uzs=Sum('amount'))['total_uzs'] or Decimal('0.00')
            curr_expense_uzs = expense_tx.filter(original_currency=curr).aggregate(total_uzs=Sum('amount'))['total_uzs'] or Decimal('0.00')
            
            if curr_income > 0 or curr_expense > 0:
                currency_summary[curr] = {
                    "income": float(curr_income),
                    "expense": float(curr_expense),
                    "net_balance": float(curr_income - curr_expense),
                    "income_uzs": float(curr_income_uzs),
                    "expense_uzs": float(curr_expense_uzs),
                    "net_balance_uzs": float(curr_income_uzs - curr_expense_uzs)
                }

        income_category_currency = income_tx.values(
            'category__id', 'category__name', 'category__icon', 'original_currency'
        ).annotate(total=Sum('original_amount'), total_uzs=Sum('amount')).order_by('category__name')

        income_currency_breakdown = []
        for item in income_category_currency:
            income_currency_breakdown.append({
                "category_id": item['category__id'],
                "category_name": item['category__name'],
                "category_icon": item['category__icon'],
                "currency": item['original_currency'],
                "amount": float(item['total'] or 0.00),
                "amount_uzs": float(item['total_uzs'] or 0.00)
            })

        expense_category_currency = expense_tx.values(
            'category__id', 'category__name', 'category__icon', 'original_currency'
        ).annotate(total=Sum('original_amount'), total_uzs=Sum('amount')).order_by('category__name')

        expense_currency_breakdown = []
        for item in expense_category_currency:
            expense_currency_breakdown.append({
                "category_id": item['category__id'],
                "category_name": item['category__name'],
                "category_icon": item['category__icon'],
                "currency": item['original_currency'],
                "amount": float(item['total'] or 0.00),
                "amount_uzs": float(item['total_uzs'] or 0.00)
            })

        return Response({
            "period": period,
            "start_date": start_date.strftime("%Y-%m-%d"),
            "end_date": end_date.strftime("%Y-%m-%d"),
            "summary": {
                "total_income": float(total_income),
                "total_expense": float(total_expense),
                "net_balance": float(net_balance)
            },
            "income_breakdown": income_breakdown,
            "expense_breakdown": expense_breakdown,
            "currency_summary": currency_summary,
            "category_currency_breakdown": {
                "income": income_currency_breakdown,
                "expense": expense_currency_breakdown
            }
        }, status=status.HTTP_200_OK)
