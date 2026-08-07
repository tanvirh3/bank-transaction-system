from decimal import Decimal

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import BankAccount, Transaction


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account already uses this email address.")
        return email


class BankAccountForm(forms.ModelForm):
    class Meta:
        model = BankAccount
        fields = ("account_holder_name", "account_number")
        widgets = {
            "account_holder_name": forms.TextInput(
                attrs={"placeholder": "Account holder name"}
            ),
            "account_number": forms.TextInput(
                attrs={"placeholder": "Example: AC-100001"}
            ),
        }

    def clean_account_number(self):
        return self.cleaned_data["account_number"].strip().upper()


class MoneyForm(forms.Form):
    amount = forms.DecimalField(
        max_digits=14,
        decimal_places=2,
        min_value=Decimal("0.01"),
        widget=forms.NumberInput(
            attrs={
                "step": "0.01",
                "min": "0.01",
                "placeholder": "0.00",
                "autofocus": True,
            }
        ),
    )


class TransactionFilterForm(forms.Form):
    transaction_type = forms.ChoiceField(
        required=False,
        choices=[("", "All transaction types"), *Transaction.Type.choices],
    )
    start_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    end_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )

    def clean(self):
        cleaned = super().clean()
        start_date = cleaned.get("start_date")
        end_date = cleaned.get("end_date")
        if start_date and end_date and start_date > end_date:
            raise forms.ValidationError("Start date cannot be after end date.")
        return cleaned
