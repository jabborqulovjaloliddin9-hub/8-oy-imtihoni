from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView, TokenBlacklistView

from .views import (
    SignUpView,
    UserProfileView,
    AccountViewSet,
    CategoryViewSet,
    TransactionViewSet,
    IncomeTransactionViewSet,
    ExpenseTransactionViewSet,
    ReportSummaryView,
    TransactionCreateListView,
    TransactionDeleteDetailUpdateView,
    TransactionHistoryView,
    TransferListCreateView,
    CategoryUpdateView
)

router = DefaultRouter()
router.register(r'accounts', AccountViewSet, basename='account')
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'transactions', TransactionViewSet, basename='transaction')
router.register(r'incomes', IncomeTransactionViewSet, basename='income')
router.register(r'expenses', ExpenseTransactionViewSet, basename='expense')

urlpatterns = [
    path('auth/signup/', SignUpView.as_view(), name='auth_signup'),
    path('auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/logout/', TokenBlacklistView.as_view(), name='token_blacklist'),
    path('auth/profile/', UserProfileView.as_view(), name='user_profile'),

    path('reports/summary/', ReportSummaryView.as_view(), name='report_summary'),

    path('transactions/create_list/', TransactionCreateListView.as_view(), name='transaction_create_list'),
    path('transactions/delete_detail_update/<int:pk>/', TransactionDeleteDetailUpdateView.as_view(), name='transaction_delete_detail_update'),
    path('transactions/history/<str:time_period>/', TransactionHistoryView.as_view(), name='transaction_history'),
    path('transactions/transfer/list_create/', TransferListCreateView.as_view(), name='transfer_list_create'),

    path('category/update/<int:pk>/', CategoryUpdateView.as_view(), name='category_update'),

    path('', include(router.urls)),
]
