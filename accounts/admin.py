from django.contrib import admin

from .models import BankAccount, Transaction


@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = (
        "account_number",
        "account_holder_name",
        "user",
        "current_balance",
        "created_at",
    )
    search_fields = ("account_number", "account_holder_name", "user__username")
    readonly_fields = ("current_balance", "created_at", "updated_at")


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = (
        "account",
        "transaction_type",
        "amount",
        "balance_after",
        "created_at",
    )
    list_filter = ("transaction_type", "created_at")
    search_fields = ("account__account_number", "account__user__username")
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    readonly_fields = (
        "account",
        "transaction_type",
        "amount",
        "balance_after",
        "created_at",
    )
