from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

@csrf_exempt
def register_vehicle(request):
    if request.method == 'POST':
        return JsonResponse({'success': True, 'vehicle_id': 1, 'message': 'Vehicle registered'})
    return JsonResponse({'error': 'Invalid method'}, status=400)

def get_my_vehicles(request):
    return JsonResponse({'vehicles': []})

@csrf_exempt
def verify_vehicle(request, vehicle_id):
    return JsonResponse({'success': True})

@csrf_exempt
def update_bank_details(request):
    return JsonResponse({'success': True})