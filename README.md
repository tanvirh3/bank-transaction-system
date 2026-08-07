# Bank Account Transaction Management System

A Django assignment project that lets authenticated users create one bank account, deposit and withdraw money, review transaction history, search and filter records, and view dashboard totals.

## Assignment coverage

- User registration, login, and logout
- Login-protected application pages
- Strict user data isolation
- One bank account per user
- Account holder name, account number, and current balance
- Positive deposit validation
- Positive withdrawal validation and overdraft prevention
- Transaction history with type, amount, date/time, and resulting balance
- Newest transactions first
- Transaction type and date filtering
- Dashboard totals using Django aggregation
- Bonus: pagination
- Bonus: CSV export
- Bonus: Bootstrap interface
- Bonus: dark mode

## Setup

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install and run:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

## Run tests

```bash
python manage.py test
```

## Main security decisions

1. Every application view uses `@login_required`.
2. Accounts are always queried with `user=request.user`.
3. Transaction queries start from the logged-in user's account.
4. Forms use POST and CSRF tokens for state-changing operations.
5. Money uses `DecimalField`, not floating-point values.
6. Deposits and withdrawals run inside `transaction.atomic()`.
7. `select_for_update()` locks the account row on databases that support row-level locks, preventing overlapping balance updates.
8. Withdrawals are rejected when the requested amount is greater than the current balance.

## Model relationship

- `User` to `BankAccount`: one-to-one
- `BankAccount` to `Transaction`: one-to-many

## Notes

SQLite is suitable for this assignment and local development. A production financial system should use PostgreSQL, environment-based secrets, HTTPS, audit logging, stronger authorization rules, and independent reconciliation controls.
