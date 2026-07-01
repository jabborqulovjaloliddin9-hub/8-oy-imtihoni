from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.db import transaction
from django.core.exceptions import ValidationError

class Account(models.Model):
    CURRENCY_CHOICES = [
        ('UZS', "O'zbek so'mi"),
        ('USD', "AQSH dollari"),
        ('EUR', "Yevro"),
        ('RUB', "Rossiya rubli"),
    ]

    ACCOUNT_TYPE_CHOICES = [
        ('CASH', "Naqd pul"),
        ('CARD', "Karta"),
        ('BANK', "Bank hisobi"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='accounts')
    name = models.CharField(max_length=100)
    balance = models.DecimalField(max_digits=15, decimal_places=2, default=0.00)
    currency = models.CharField(max_length=5, choices=CURRENCY_CHOICES, default='UZS')
    account_type = models.CharField(max_length=10, choices=ACCOUNT_TYPE_CHOICES, default='CASH')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.balance} {self.currency})"

class Transfer(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transfers')
    from_account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='transfers_from')
    to_account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='transfers_to')
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    date = models.DateField(default=timezone.localdate)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        if self.amount <= 0:
            raise ValidationError("O'tkazma summasi noldan katta bo'lishi kerak.")
        if self.from_account_id == self.to_account_id:
            raise ValidationError("Pulni o'z hisobingizdan o'z hisobingizga o'tkaza olmaysiz.")
        if self.from_account.balance < self.amount:
            raise ValidationError("Jo'natuvchi hisobda mablag' yetarli emas.")

    @transaction.atomic
    def save(self, *args, **kwargs):
        self.clean()
        is_new = self.pk is None
        if is_new:
            super().save(*args, **kwargs)
            self.from_account.balance -= self.amount
            self.from_account.save()
            self.to_account.balance += self.amount
            self.to_account.save()
        else:
            old = Transfer.objects.select_for_update().get(pk=self.pk)
            old.from_account.balance += old.amount
            old.from_account.save()
            old.to_account.balance -= old.amount
            old.to_account.save()
            super().save(*args, **kwargs)
            self.from_account.refresh_from_db()
            self.from_account.balance -= self.amount
            self.from_account.save()
            self.to_account.refresh_from_db()
            self.to_account.balance += self.amount
            self.to_account.save()

    @transaction.atomic
    def delete(self, *args, **kwargs):
        self.from_account.balance += self.amount
        self.from_account.save()
        self.to_account.balance -= self.amount
        self.to_account.save()
        super().delete(*args, **kwargs)

    def __str__(self):
        return f"O'tkazma: {self.from_account.name} -> {self.to_account.name} ({self.amount} UZS)"
