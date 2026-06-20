from django.urls import path
from . import views

urlpatterns = [
    path('request/', views.request_ride, name='request_ride'),
    path('status/<int:ride_id>/', views.ride_status, name='ride_status'),
    path('start/<int:ride_id>/', views.start_ride, name='start_ride'),
    path('end/<int:ride_id>/', views.end_ride, name='end_ride'),
    path('driver-location/', views.update_driver_location, name='driver_location'),
    path('nearby-drivers/', views.get_nearby_drivers, name='nearby_drivers'),
]