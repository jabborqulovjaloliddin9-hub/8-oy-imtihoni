from django.contrib import admin
from .models import Account, Category, Transaction

@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'balance', 'currency', 'account_type', 'created_at')
    list_filter = ('currency', 'account_type', 'user')
    search_fields = ('name', 'user__username')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'type', 'user', 'icon', 'created_at')
    list_filter = ('type', 'user')
    search_fields = ('name', 'user__username')


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('type', 'amount', 'account', 'category', 'user', 'date')
    list_filter = ('type', 'date', 'account', 'category', 'user')
    search_fields = ('description', 'user__username', 'category__name', 'account__name')
    date_hierarchy = 'date'
