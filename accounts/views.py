import csv
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction as db_transaction
from django.db.models import Count, Q, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.core.paginator import Paginator

from .forms import (
    BankAccountForm,
    MoneyForm,
    RegistrationForm,
    TransactionFilterForm,
)
from .models import BankAccount, Transaction


def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Registration completed. Create your bank account.")
        return redirect("create_account")

    return render(request, "registration/register.html", {"form": form})


def _user_account(user):
    return BankAccount.objects.filter(user=user).first()


def _filtered_transactions(request, account):
    queryset = Transaction.objects.filter(account=account)
    form = TransactionFilterForm(request.GET or None)

    if form.is_valid():
        transaction_type = form.cleaned_data.get("transaction_type")
        start_date = form.cleaned_data.get("start_date")
        end_date = form.cleaned_data.get("end_date")

        if transaction_type:
            queryset = queryset.filter(transaction_type=transaction_type)
        if start_date:
            queryset = queryset.filter(created_at__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(created_at__date__lte=end_date)

    return queryset, form


@login_required
def dashboard(request):
    account = _user_account(request.user)
    if not account:
        return render(request, "accounts/dashboard.html", {"account": None})

    totals = account.transactions.aggregate(
        total_deposits=Sum(
            "amount",
            filter=Q(transaction_type=Transaction.Type.DEPOSIT),
            default=Decimal("0.00"),
        ),
        total_withdrawals=Sum(
            "amount",
            filter=Q(transaction_type=Transaction.Type.WITHDRAWAL),
            default=Decimal("0.00"),
        ),
        total_transactions=Count("id"),
    )

    context = {
        "account": account,
        "total_deposits": totals["total_deposits"],
        "total_withdrawals": totals["total_withdrawals"],
        "total_transactions": totals["total_transactions"],
        "recent_transactions": account.transactions.all()[:5],
    }
    return render(request, "accounts/dashboard.html", context)


@login_required
def create_account(request):
    if BankAccount.objects.filter(user=request.user).exists():
        messages.info(request, "You already have a bank account.")
        return redirect("dashboard")

    initial_name = request.user.get_full_name() or request.user.username
    form = BankAccountForm(
        request.POST or None,
        initial={"account_holder_name": initial_name},
    )

    if request.method == "POST" and form.is_valid():
        account = form.save(commit=False)
        account.user = request.user
        account.save()
        messages.success(request, "Bank account created successfully.")
        return redirect("dashboard")

    return render(request, "accounts/create_account.html", {"form": form})


@login_required
def deposit(request):
    account = get_object_or_404(BankAccount, user=request.user)
    form = MoneyForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        amount = form.cleaned_data["amount"]

        with db_transaction.atomic():
            locked_account = BankAccount.objects.select_for_update().get(
                pk=account.pk,
                user=request.user,
            )
            locked_account.current_balance += amount
            locked_account.save(update_fields=["current_balance", "updated_at"])
            Transaction.objects.create(
                account=locked_account,
                transaction_type=Transaction.Type.DEPOSIT,
                amount=amount,
                balance_after=locked_account.current_balance,
            )

        messages.success(request, f"Deposit of ${amount:,.2f} completed.")
        return redirect("dashboard")

    return render(
        request,
        "accounts/money_form.html",
        {"form": form, "account": account, "action": "Deposit"},
    )


@login_required
def withdraw(request):
    account = get_object_or_404(BankAccount, user=request.user)
    form = MoneyForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        amount = form.cleaned_data["amount"]

        with db_transaction.atomic():
            locked_account = BankAccount.objects.select_for_update().get(
                pk=account.pk,
                user=request.user,
            )

            if amount > locked_account.current_balance:
                form.add_error("amount", "Insufficient balance. Overdraft is not allowed.")
            else:
                locked_account.current_balance -= amount
                locked_account.save(update_fields=["current_balance", "updated_at"])
                Transaction.objects.create(
                    account=locked_account,
                    transaction_type=Transaction.Type.WITHDRAWAL,
                    amount=amount,
                    balance_after=locked_account.current_balance,
                )
                messages.success(request, f"Withdrawal of ${amount:,.2f} completed.")
                return redirect("dashboard")

    return render(
        request,
        "accounts/money_form.html",
        {"form": form, "account": account, "action": "Withdraw"},
    )


@login_required
def transaction_history(request):
    account = get_object_or_404(BankAccount, user=request.user)
    queryset, filter_form = _filtered_transactions(request, account)

    paginator = Paginator(queryset, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    query_params = request.GET.copy()
    query_params.pop("page", None)

    context = {
        "account": account,
        "filter_form": filter_form,
        "page_obj": page_obj,
        "query_string": query_params.urlencode(),
    }
    return render(request, "accounts/transaction_history.html", context)


@login_required
def export_transactions_csv(request):
    account = get_object_or_404(BankAccount, user=request.user)
    queryset, filter_form = _filtered_transactions(request, account)

    if not filter_form.is_valid():
        messages.error(request, "Please correct the filters before exporting.")
        return redirect("transaction_history")

    response = HttpResponse(content_type="text/csv")
    filename = f"transactions-{timezone.localdate().isoformat()}.csv"
    response["Content-Disposition"] = f'attachment; filename="{filename}"'

    writer = csv.writer(response)
    writer.writerow(
        ["Type", "Amount", "Date and Time", "Balance After Transaction"]
    )

    for item in queryset:
        writer.writerow(
            [
                item.get_transaction_type_display(),
                f"{item.amount:.2f}",
                timezone.localtime(item.created_at).strftime("%Y-%m-%d %H:%M:%S"),
                f"{item.balance_after:.2f}",
            ]
        )

    return response
