from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Account, Category, Transaction, Transfer

class CustomTransactionAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password123')
        
        response = self.client.post(reverse('token_obtain_pair'), {
            'username': 'testuser',
            'password': 'password123'
        })
        self.token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.token)

        self.acc1 = Account.objects.create(user=self.user, name="Uzcard", balance=100000.00, currency='UZS')
        self.acc2 = Account.objects.create(user=self.user, name="Humo", balance=50000.00, currency='UZS')

        self.cat = Category.objects.create(name="Oylik", type="INCOME")
        self.cat_expense = Category.objects.create(name="Transport", type="EXPENSE", user=self.user)

    def test_custom_create_list_endpoints(self):
        url = reverse('transaction_create_list')
        data = {
            'original_amount': 20000.00,
            'original_currency': 'UZS',
            'type': 'INCOME',
            'account': self.acc1.id,
            'category': self.cat.id,
            'description': 'Kirim testi'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        tx_id = response.data['id']

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

        detail_url = reverse('transaction_delete_detail_update', kwargs={'pk': tx_id})
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['description'], 'Kirim testi')

    def test_transfer_endpoint(self):
        url = reverse('transfer_list_create')
        data = {
            'from_account': self.acc1.id,
            'to_account': self.acc2.id,
            'amount': 30000.00,
            'description': 'Uzcarddan Humoga o\'tkazma'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.acc1.refresh_from_db()
        self.acc2.refresh_from_db()
        self.assertEqual(float(self.acc1.balance), 70000.00)
        self.assertEqual(float(self.acc2.balance), 80000.00)

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_history_endpoint(self):
        Transaction.objects.create(
            user=self.user,
            type='EXPENSE',
            original_amount=10000.00,
            original_currency='UZS',
            account=self.acc1,
            category=self.cat_expense
        )
        url = reverse('transaction_history', kwargs={'time_period': 'week'})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_category_update_endpoint(self):
        url = reverse('category_update', kwargs={'pk': self.cat_expense.id})
        data = {
            'name': 'Transport Yangi',
            'icon': '🚌'
        }
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.cat_expense.refresh_from_db()
        self.assertEqual(self.cat_expense.name, 'Transport Yangi')
        self.assertEqual(self.cat_expense.icon, '🚌')