from django.urls import path
from . import views

urlpatterns = [
    path('wallet/', views.get_wallet, name='wallet'),
    path('add-money/', views.add_money, name='add_money'),
    path('transfer/', views.transfer_to_bank, name='transfer'),
    path('payment-qr/<int:ride_id>/', views.generate_payment_qr, name='payment_qr'),
    path('confirm-payment/', views.confirm_payment, name='confirm_payment'),
]