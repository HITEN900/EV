from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Wallet, Transaction
from rides.models import RideRequest
import json
import random

def get_wallet(request):
    user_id = request.GET.get('user_id')
    if user_id:
        wallet, created = Wallet.objects.get_or_create(user_id=user_id)
        return JsonResponse({
            'balance': float(wallet.balance),
            'user_id': user_id,
            'currency': 'INR'
        })
    return JsonResponse({'error': 'User ID required'}, status=400)

@csrf_exempt
def add_money(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            wallet, created = Wallet.objects.get_or_create(user_id=data['user_id'])
            amount = float(data['amount'])
            wallet.balance += amount
            wallet.save()
            
            Transaction.objects.create(
                user_id=data['user_id'],
                amount=amount,
                transaction_type='credit',
                payment_status=True
            )
            
            return JsonResponse({
                'success': True,
                'new_balance': float(wallet.balance),
                'message': f'₹{amount} added successfully'
            })
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    return JsonResponse({'error': 'Invalid method'}, status=400)

@csrf_exempt
def transfer_to_bank(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            wallet = Wallet.objects.get(user_id=data['owner_id'])
            amount = float(data['amount'])
            
            if wallet.balance >= amount:
                wallet.balance -= amount
                wallet.save()
                
                Transaction.objects.create(
                    user_id=data['owner_id'],
                    amount=amount,
                    transaction_type='debit',
                    payment_status=True
                )
                
                return JsonResponse({
                    'success': True,
                    'message': f'₹{amount} transferred to bank account',
                    'remaining_balance': float(wallet.balance)
                })
            return JsonResponse({
                'success': False,
                'error': 'Insufficient balance',
                'available': float(wallet.balance)
            }, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    return JsonResponse({'error': 'Invalid method'}, status=400)

@csrf_exempt
def generate_payment_qr(request, ride_id):
    try:
        ride = RideRequest.objects.get(id=ride_id)
        qr_data = f"EVGO|{ride_id}|{ride.final_amount}"
        return JsonResponse({
            'qr_code': qr_data,
            'amount': float(ride.final_amount),
            'ride_id': ride_id,
            'upi_id': 'evgo@okhdfcbank'
        })
    except:
        return JsonResponse({'error': 'Ride not found'}, status=404)

@csrf_exempt
def confirm_payment(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            ride = RideRequest.objects.get(id=data['ride_id'])
            
            user_wallet, created = Wallet.objects.get_or_create(user_id=ride.user.id)
            
            if user_wallet.balance >= ride.final_amount:
                user_wallet.balance -= ride.final_amount
                user_wallet.save()
                
                if ride.driver:
                    driver_wallet, created = Wallet.objects.get_or_create(user_id=ride.driver.id)
                    driver_wallet.balance += ride.final_amount
                    driver_wallet.save()
                
                Transaction.objects.create(
                    user_id=ride.user.id,
                    ride=ride,
                    amount=ride.final_amount,
                    transaction_type='debit',
                    payment_status=True
                )
                
                return JsonResponse({
                    'success': True,
                    'message': 'Payment successful',
                    'amount': float(ride.final_amount)
                })
            else:
                return JsonResponse({
                    'success': False,
                    'error': 'Insufficient wallet balance',
                    'required': float(ride.final_amount),
                    'available': float(user_wallet.balance)
                }, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    return JsonResponse({'error': 'Invalid method'}, status=400)