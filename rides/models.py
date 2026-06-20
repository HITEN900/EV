from django.db import models
from accounts.models import CustomUser

class RideRequest(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('started', 'Started'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='ride_requests')
    driver = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='ride_drivers')
    pickup_location = models.CharField(max_length=500, default='')
    pickup_lat = models.DecimalField(max_digits=10, decimal_places=6, default=0)
    pickup_lng = models.DecimalField(max_digits=10, decimal_places=6, default=0)
    destination_location = models.CharField(max_length=500, default='')
    destination_lat = models.DecimalField(max_digits=10, decimal_places=6, default=0)
    destination_lng = models.DecimalField(max_digits=10, decimal_places=6, default=0)
    distance_km = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    fare_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    final_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    pickup_otp = models.CharField(max_length=6, default='')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"Ride {self.id} - {self.status}"

class DriverLocation(models.Model):
    driver = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    latitude = models.DecimalField(max_digits=10, decimal_places=6, default=0)
    longitude = models.DecimalField(max_digits=10, decimal_places=6, default=0)
    is_online = models.BooleanField(default=False)
    last_updated = models.DateTimeField(auto_now=True)