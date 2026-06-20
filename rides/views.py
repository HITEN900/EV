from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from .models import RideRequest, DriverLocation
from accounts.models import CustomUser
import json
import random

@csrf_exempt
def request_ride(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            otp = str(random.randint(100000, 999999))
            
            vehicle_rates = {'bike': 6, 'scooty': 6, 'auto': 9, 'cab': 25}
            rate = vehicle_rates.get(data.get('vehicle_type', 'bike'), 6)
            
            pickup_lat = float(data.get('pickup_lat', 20.2961))
            pickup_lng = float(data.get('pickup_lng', 85.8245))
            dest_lat = float(data.get('destination_lat', 20.2500))
            dest_lng = float(data.get('destination_lng', 85.8167))
            
            distance = abs(pickup_lat - dest_lat) + abs(pickup_lng - dest_lng)
            distance = distance * 111
            distance = max(1, round(distance, 1))
            
            fare = distance * rate
            if distance < 2:
                fare = fare * 1.5
            
            user_id = data.get('user_id')
            is_first_ride = not RideRequest.objects.filter(user_id=user_id).exists() if user_id else True
            discount = fare * 0.1 if is_first_ride else 0
            final_fare = round(fare - discount)
            
            ride = RideRequest.objects.create(
                user_id=user_id if user_id else 1,
                pickup_location=f"{pickup_lat}, {pickup_lng}",
                pickup_lat=pickup_lat,
                pickup_lng=pickup_lng,
                destination_location=f"{dest_lat}, {dest_lng}",
                destination_lat=dest_lat,
                destination_lng=dest_lng,
                distance_km=distance,
                fare_amount=round(fare),
                discount_amount=round(discount),
                final_amount=final_fare,
                pickup_otp=otp,
                status='pending'
            )
            
            driver = CustomUser.objects.filter(user_type='owner').first()
            if driver:
                ride.driver = driver
                ride.status = 'accepted'
                ride.accepted_at = timezone.now()
                ride.save()
            
            return JsonResponse({
                'success': True,
                'ride_id': ride.id,
                'otp': otp,
                'fare': final_fare,
                'distance': distance,
                'status': ride.status
            })
        except Exception as e:
            return JsonResponse({'error': str(e), 'success': False}, status=400)
    return JsonResponse({'error': 'Invalid method'}, status=400)

@csrf_exempt
def ride_status(request, ride_id):
    try:
        ride = RideRequest.objects.get(id=ride_id)
        driver_info = {}
        if ride.driver:
            driver_loc = DriverLocation.objects.filter(driver=ride.driver).first()
            driver_info = {
                'driver_name': ride.driver.get_full_name() or ride.driver.first_name or 'Raj Driver',
                'driver_phone': ride.driver.phone_number or '+91 9876543210',
                'driver_lat': float(driver_loc.latitude) if driver_loc else 20.2961,
                'driver_lng': float(driver_loc.longitude) if driver_loc else 85.8245,
            }
        
        return JsonResponse({
            'status': ride.status,
            'otp': ride.pickup_otp,
            'fare': float(ride.final_amount),
            **driver_info
        })
    except RideRequest.DoesNotExist:
        return JsonResponse({'error': 'Ride not found'}, status=404)

@csrf_exempt
def start_ride(request, ride_id):
    try:
        ride = RideRequest.objects.get(id=ride_id)
        ride.status = 'started'
        ride.started_at = timezone.now()
        ride.save()
        return JsonResponse({'success': True, 'status': 'started'})
    except:
        return JsonResponse({'error': 'Ride not found'}, status=404)

@csrf_exempt
def end_ride(request, ride_id):
    try:
        ride = RideRequest.objects.get(id=ride_id)
        ride.status = 'completed'
        ride.completed_at = timezone.now()
        ride.save()
        return JsonResponse({
            'success': True,
            'amount': float(ride.final_amount),
            'ride_id': ride_id
        })
    except:
        return JsonResponse({'error': 'Ride not found'}, status=404)

@csrf_exempt
def update_driver_location(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            driver_loc, created = DriverLocation.objects.get_or_create(driver_id=data['driver_id'])
            driver_loc.latitude = data['latitude']
            driver_loc.longitude = data['longitude']
            driver_loc.is_online = data.get('is_online', True)
            driver_loc.save()
            return JsonResponse({'success': True})
        except:
            return JsonResponse({'error': 'Invalid data'}, status=400)
    return JsonResponse({'error': 'Invalid method'}, status=400)

def get_nearby_drivers(request):
    lat = float(request.GET.get('lat', 20.2961))
    lng = float(request.GET.get('lng', 85.8245))
    drivers = DriverLocation.objects.filter(is_online=True)[:5]
    driver_list = []
    for d in drivers:
        driver_list.append({
            'id': d.driver.id,
            'name': d.driver.first_name or 'Driver',
            'lat': float(d.latitude),
            'lng': float(d.longitude),
            'vehicle': 'EV ' + ('Bike' if d.driver.vehicles.first() else 'Auto')
        })
    return JsonResponse({'drivers': driver_list})