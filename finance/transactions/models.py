from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.db import transaction
from django.core.exceptions import ValidationError
from decimal import Decimal
import urllib.request
import json
import time
from finance.accounts.models import Account

_rates_cache = {}
_rates_cache_time = 0.0

def get_exchange_rates():
    global _rates_cache, _rates_cache_time
    if _rates_cache and (time.time() - _rates_cache_time < 3600):
        return _rates_cache
    
    try:
        url = "https://cbu.uz/uz/arkhiv-kursov-valyut/json/"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as response:
            data = json.loads(response.read().decode('utf-8'))
            rates = {}
            for item in data:
                ccy = item.get('Ccy')
                rate = item.get('Rate')
                if ccy and rate:
                    rates[ccy] = float(rate)
            _rates_cache = rates
            _rates_cache_time = time.time()
            return rates
    except Exception:
        fallback = {
            'USD': 12600.0,
            'EUR': 13600.0,
            'RUB': 140.0,
        }
        if _rates_cache:
            return _rates_cache
        return fallback

class Category(models.Model):
    TYPE_CHOICES = [
        ('INCOME', "Kirim"),
        ('EXPENSE', "Chiqim"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='categories', null=True, blank=True)
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    icon = models.CharField(max_length=50, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return f"{self.name} ({self.get_type_display()})"

class Transaction(models.Model):
    TYPE_CHOICES = [
        ('INCOME', "Kirim"),
        ('EXPENSE', "Chiqim"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    amount = models.DecimalField(max_digits=15, decimal_places=2, blank=True)
    original_amount = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    original_currency = models.CharField(max_length=5, choices=Account.CURRENCY_CHOICES, default='UZS')
    date = models.DateField(default=timezone.localdate)
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='transactions')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='transactions')
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        if self.original_amount is None:
            if self.amount is not None:
                self.original_amount = self.amount
                self.original_currency = 'UZS'
            else:
                raise ValidationError("Tranzaksiya summasi ko'rsatilishi kerak.")

        if self.original_amount <= 0:
            raise ValidationError("Tranzaksiya summasi noldan katta bo'lishi kerak.")

        if self.original_currency == 'UZS':
            self.amount = self.original_amount
        else:
            rates = get_exchange_rates()
            rate = rates.get(self.original_currency)
            if not rate:
                raise ValidationError(f"Valyuta kursi topilmadi: {self.original_currency}")
            self.amount = Decimal(str(self.original_amount)) * Decimal(str(rate))
            self.amount = self.amount.quantize(Decimal('0.01'))

        if self.category.type != self.type:
            raise ValidationError("Kategoriya turi tranzaksiya turiga mos kelishi kerak.")

    @transaction.atomic
    def save(self, *args, **kwargs):
        self.clean()
        is_new = self.pk is None
        
        if is_new:
            super().save(*args, **kwargs)
            account = self.account
            if self.type == 'INCOME':
                account.balance += self.amount
            else:
                account.balance -= self.amount
            account.save()
        else:
            old = Transaction.objects.select_for_update().get(pk=self.pk)
            old_amount = old.amount
            old_account = old.account
            old_type = old.type
            
            super().save(*args, **kwargs)
            
            if old_type == 'INCOME':
                old_account.balance -= old_amount
            else:
                old_account.balance += old_amount
            old_account.save()
            
            if old_account.id == self.account.id:
                self.account.refresh_from_db()
            
            account = self.account
            if self.type == 'INCOME':
                account.balance += self.amount
            else:
                account.balance -= self.amount
            account.save()

    @transaction.atomic
    def delete(self, *args, **kwargs):
        account = self.account
        if self.type == 'INCOME':
            account.balance -= self.amount
        else:
            account.balance += self.amount
        account.save()
        super().delete(*args, **kwargs)

    def __str__(self):
        return f"{self.type}: {self.amount} ({self.date})"
