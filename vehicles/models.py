from django.db import models
from accounts.models import CustomUser

class Vehicle(models.Model):
    VEHICLE_TYPES = (
        ('bike', 'Bike (₹6/km)'),
        ('scooty', 'Scooty (₹6/km)'),
        ('auto', 'Auto (₹9/km)'),
        ('cab', 'Cab (₹25/km)'),
    )
    
    STATUS_CHOICES = (
        ('pending', 'Pending Verification'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
    )
    
    owner = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='vehicles')
    vehicle_type = models.CharField(max_length=10, choices=VEHICLE_TYPES)
    vehicle_number = models.CharField(max_length=20, unique=True)
    vehicle_model = models.CharField(max_length=100)
    rc_photo = models.ImageField(upload_to='vehicles/rc/', null=True, blank=True)
    vehicle_photo = models.ImageField(upload_to='vehicles/photos/', null=True, blank=True)
    is_available = models.BooleanField(default=True)
    verification_status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.vehicle_number} - {self.vehicle_type}"

class OwnerBankDetail(models.Model):
    owner = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    bank_name = models.CharField(max_length=100)
    account_number = models.CharField(max_length=20)
    ifsc_code = models.CharField(max_length=11)
    account_holder_name = models.CharField(max_length=100)
    upi_id = models.CharField(max_length=100, null=True, blank=True)
    verified = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.owner.username} - {self.bank_name}"