from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import BankAccount, Transaction


class BankingTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="alice", password="StrongPass123")
        self.other_user = User.objects.create_user(username="bob", password="StrongPass123")
        self.account = BankAccount.objects.create(
            user=self.user,
            account_holder_name="Alice Example",
            account_number="AC-1001",
            current_balance=Decimal("100.00"),
        )
        self.other_account = BankAccount.objects.create(
            user=self.other_user,
            account_holder_name="Bob Example",
            account_number="AC-1002",
            current_balance=Decimal("500.00"),
        )

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_deposit_updates_balance_and_creates_transaction(self):
        self.client.login(username="alice", password="StrongPass123")
        response = self.client.post(reverse("deposit"), {"amount": "50.00"})

        self.assertRedirects(response, reverse("dashboard"))
        self.account.refresh_from_db()
        self.assertEqual(self.account.current_balance, Decimal("150.00"))
        self.assertTrue(
            Transaction.objects.filter(
                account=self.account,
                transaction_type=Transaction.Type.DEPOSIT,
                amount=Decimal("50.00"),
                balance_after=Decimal("150.00"),
            ).exists()
        )

    def test_withdrawal_prevents_overdraft(self):
        self.client.login(username="alice", password="StrongPass123")
        response = self.client.post(reverse("withdraw"), {"amount": "150.00"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Insufficient balance")
        self.account.refresh_from_db()
        self.assertEqual(self.account.current_balance, Decimal("100.00"))
        self.assertEqual(self.account.transactions.count(), 0)

    def test_user_cannot_access_other_users_transactions(self):
        Transaction.objects.create(
            account=self.other_account,
            transaction_type=Transaction.Type.DEPOSIT,
            amount=Decimal("25.00"),
            balance_after=Decimal("525.00"),
        )
        self.client.login(username="alice", password="StrongPass123")
        response = self.client.get(reverse("transaction_history"))

        self.assertNotContains(response, "525.00")
        self.assertNotContains(response, "AC-1002")

    def test_transaction_filter(self):
        Transaction.objects.create(
            account=self.account,
            transaction_type=Transaction.Type.DEPOSIT,
            amount=Decimal("20.00"),
            balance_after=Decimal("120.00"),
        )
        Transaction.objects.create(
            account=self.account,
            transaction_type=Transaction.Type.WITHDRAWAL,
            amount=Decimal("10.00"),
            balance_after=Decimal("110.00"),
        )
        self.client.login(username="alice", password="StrongPass123")
        response = self.client.get(
            reverse("transaction_history"),
            {"transaction_type": Transaction.Type.DEPOSIT},
        )

        self.assertContains(response, "20.00")
        self.assertNotContains(response, "10.00")
