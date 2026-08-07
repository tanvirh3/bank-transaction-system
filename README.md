# Bank Account Transaction Management System

A Django web application that allows authenticated users to create and manage their own bank account, deposit and withdraw money, review transaction history, search and filter transactions, and view account statistics from a dashboard.

## Features

* User registration, login, and logout
* Login-protected application pages
* User data isolation
* One bank account per user
* Account holder name, account number, and current balance
* Deposit validation
* Withdrawal validation and overdraft prevention
* Transaction history with:

  * Transaction type
  * Amount
  * Date and time
  * Balance after transaction
* Newest transactions displayed first
* Filter transactions by type
* Filter transactions by date
* Dashboard statistics:

  * Current Balance
  * Total Deposits
  * Total Withdrawals
  * Total Transactions

## Bonus Features

* Pagination
* CSV transaction export
* Bootstrap responsive interface
* Dark mode

## Technologies Used

* Python
* Django
* SQLite
* HTML
* CSS
* Bootstrap
* JavaScript

## Setup Instructions

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd bank-transaction-system
```

### 2. Create a virtual environment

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

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply database migrations

```bash
python manage.py migrate
```

### 5. Run the application

```bash
python manage.py runserver
```

Open the application at:

```text
http://127.0.0.1:8000/
```

### Optional: Create an Admin User

```bash
python manage.py createsuperuser
```

The Django Admin panel can then be accessed at:

```text
http://127.0.0.1:8000/admin/
```

## Sample Database

A sample SQLite database is included in the repository:

```text
db.sqlite3
```

The database contains sample application data for demonstration and assignment evaluation.

All account numbers, users, balances, and transactions in the sample database are demonstration data only.

## Screenshots

### Registration

![Registration](screenshots/registration.jpg)

### Login

![Login](screenshots/login.jpg)

### Dashboard

![Dashboard](screenshots/dashboard.jpg)

### Deposit / Withdraw

![Deposit and Withdraw](screenshots/deposit.jpg)

### Transaction History

![Transaction History](screenshots/transaction_history.jpg)

> The screenshots are stored inside the `screenshots/` directory.

## Run Tests

```bash
python manage.py test
```

## Security Implementation

The application includes several controls to protect user accounts and transaction data.

1. Application views use `@login_required` to prevent unauthenticated access.
2. Bank accounts are queried using `user=request.user`.
3. Transaction queries are restricted to the logged-in user's bank account.
4. State-changing forms use the POST method and Django CSRF protection.
5. Financial values use `DecimalField` instead of floating-point values.
6. Deposits and withdrawals run inside `transaction.atomic()`.
7. `select_for_update()` is used to protect balance updates on databases that support row-level locking.
8. Withdrawal requests are rejected when the requested amount exceeds the current balance.
9. Users cannot access another user's bank account or transaction history.

## Model Relationships

### User → BankAccount

One-to-One relationship.

Each registered user can have one bank account.

```text
User 1 ───── 1 BankAccount
```

### BankAccount → Transaction

One-to-Many relationship.

One bank account can contain many transactions.

```text
BankAccount 1 ───── Many Transactions
```

## Project Structure

```text
bank-transaction-system/
│
├── accounts/
├── bank_system/
├── static/
├── templates/
├── screenshots/
├── db.sqlite3
├── manage.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Notes

SQLite is used because it is suitable for this assignment and local development.

A real production financial application should use additional controls such as PostgreSQL, environment-based secrets, HTTPS, detailed audit logging, stronger authorization policies, monitoring, backups, and independent financial reconciliation.
