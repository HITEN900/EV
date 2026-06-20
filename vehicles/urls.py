from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_vehicle, name='register_vehicle'),
    path('my-vehicles/', views.get_my_vehicles, name='my_vehicles'),
    path('verify/<int:vehicle_id>/', views.verify_vehicle, name='verify_vehicle'),
    path('bank-details/', views.update_bank_details, name='bank_details'),
]