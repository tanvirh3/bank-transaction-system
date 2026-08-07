from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("register/", views.register_view, name="register"),
    path("account/create/", views.create_account, name="create_account"),
    path("deposit/", views.deposit, name="deposit"),
    path("withdraw/", views.withdraw, name="withdraw"),
    path("transactions/", views.transaction_history, name="transaction_history"),
    path("transactions/export/", views.export_transactions_csv, name="export_transactions_csv"),
]
