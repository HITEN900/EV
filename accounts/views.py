from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib.auth import authenticate, login
from django.contrib.auth.hashers import make_password
from django.views.decorators.csrf import csrf_exempt
from .models import CustomUser, OTPVerification
import random
import json
import secrets
import requests

# ============ HOME PAGE VIEW ============
def home(request):
    """Home page view"""
    return render(request, 'home.html')

# ============ REGULAR AUTH VIEWS ============
@csrf_exempt
def register(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            if CustomUser.objects.filter(phone_number=data['phone']).exists():
                return JsonResponse({'success': False, 'error': 'Phone number already registered'})
            
            user = CustomUser.objects.create(
                username=data['phone'],
                email=data['email'],
                phone_number=data['phone'],
                password=make_password(data['password']),
                user_type=data['user_type'],
                first_name=data['name']
            )
            return JsonResponse({'success': True, 'user_id': user.id, 'message': 'Registration successful'})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    return JsonResponse({'error': 'Invalid method'}, status=400)

@csrf_exempt
def login_view(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user = authenticate(username=data['phone'], password=data['password'])
            if user:
                login(request, user)
                return JsonResponse({
                    'success': True, 
                    'user': {
                        'id': user.id,
                        'name': user.first_name,
                        'email': user.email,
                        'phone': user.phone_number,
                        'type': user.user_type
                    }
                })
            return JsonResponse({'success': False, 'error': 'Invalid credentials'})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    return JsonResponse({'error': 'Invalid method'}, status=400)

@csrf_exempt
def send_otp(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            phone = data['phone']
            otp = str(random.randint(100000, 999999))
            
            OTPVerification.objects.filter(phone_number=phone).delete()
            OTPVerification.objects.create(
                phone_number=phone,
                otp=otp,
                is_verified=False
            )
            
            print(f"=====================================")
            print(f"🔐 OTP for {phone}: {otp}")
            print(f"=====================================")
            
            return JsonResponse({'success': True, 'message': 'OTP sent successfully'})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    return JsonResponse({'error': 'Invalid method'}, status=400)

@csrf_exempt
def verify_otp(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            otp_record = OTPVerification.objects.filter(
                phone_number=data['phone'],
                otp=data['otp'],
                is_verified=False
            ).first()
            
            if otp_record:
                otp_record.is_verified = True
                otp_record.save()
                return JsonResponse({'success': True, 'verified': True})
            return JsonResponse({'success': False, 'verified': False})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    return JsonResponse({'error': 'Invalid method'}, status=400)

def get_profile(request):
    if request.user.is_authenticated:
        return JsonResponse({
            'id': request.user.id,
            'name': request.user.first_name,
            'email': request.user.email,
            'phone': request.user.phone_number,
            'type': request.user.user_type
        })
    return JsonResponse({'error': 'Not logged in'}, status=401)

# ============ GOOGLE OAUTH VIEWS ============
# Replace with your actual Google OAuth credentials
GOOGLE_CLIENT_ID = 'YOUR_GOOGLE_CLIENT_ID.apps.googleusercontent.com'
GOOGLE_CLIENT_SECRET = 'YOUR_GOOGLE_CLIENT_SECRET'
GOOGLE_REDIRECT_URI = 'http://localhost:8000/auth/google/callback/'

def google_login(request):
    """Redirect to Google OAuth page"""
    state = secrets.token_urlsafe(32)
    request.session['oauth_state'] = state
    
    params = {
        'client_id': GOOGLE_CLIENT_ID,
        'redirect_uri': GOOGLE_REDIRECT_URI,
        'response_type': 'code',
        'scope': 'email profile',
        'state': state,
        'access_type': 'offline',
        'prompt': 'consent'
    }
    
    auth_url = 'https://accounts.google.com/o/oauth2/v2/auth?' + '&'.join([f"{k}={v}" for k, v in params.items()])
    return redirect(auth_url)

def google_callback(request):
    """Handle Google OAuth callback"""
    code = request.GET.get('code')
    state = request.GET.get('state')
    
    if state != request.session.get('oauth_state'):
        return JsonResponse({'error': 'Invalid state parameter'}, status=400)
    
    # Exchange code for access token
    token_data = {
        'client_id': GOOGLE_CLIENT_ID,
        'client_secret': GOOGLE_CLIENT_SECRET,
        'code': code,
        'grant_type': 'authorization_code',
        'redirect_uri': GOOGLE_REDIRECT_URI
    }
    
    try:
        token_response = requests.post('https://oauth2.googleapis.com/token', data=token_data)
        token_info = token_response.json()
        access_token = token_info.get('access_token')
        
        # Get user info
        user_info_response = requests.get(
            'https://www.googleapis.com/oauth2/v2/userinfo',
            headers={'Authorization': f'Bearer {access_token}'}
        )
        user_info = user_info_response.json()
        
        email = user_info.get('email')
        name = user_info.get('name', email.split('@')[0] if email else 'Google User')
        
        user, created = CustomUser.objects.get_or_create(
            email=email,
            defaults={
                'username': email,
                'first_name': name,
                'phone_number': email[:10] if email else '0000000000',
                'user_type': 'user'
            }
        )
        
        login(request, user)
        return redirect('/')
    except Exception as e:
        print(f"Google OAuth error: {e}")
        return redirect('/login/')

# ============ APPLE OAUTH VIEWS ============
APPLE_CLIENT_ID = 'YOUR_APPLE_CLIENT_ID'
APPLE_REDIRECT_URI = 'http://localhost:8000/auth/apple/callback/'

def apple_login(request):
    """Redirect to Apple OAuth page"""
    state = secrets.token_urlsafe(32)
    request.session['oauth_state'] = state
    
    params = {
        'client_id': APPLE_CLIENT_ID,
        'redirect_uri': APPLE_REDIRECT_URI,
        'response_type': 'code',
        'scope': 'name email',
        'state': state,
        'response_mode': 'form_post'
    }
    
    auth_url = 'https://appleid.apple.com/auth/authorize?' + '&'.join([f"{k}={v}" for k, v in params.items()])
    return redirect(auth_url)

def apple_callback(request):
    """Handle Apple OAuth callback"""
    if request.method == 'POST':
        code = request.POST.get('code')
        email = request.POST.get('email', 'apple_user@example.com')
        name = request.POST.get('name', 'Apple User')
        
        user, created = CustomUser.objects.get_or_create(
            email=email,
            defaults={
                'username': email,
                'first_name': name,
                'phone_number': email[:10] if email else '0000000000',
                'user_type': 'user'
            }
        )
        
        login(request, user)
    
    return redirect('/')

# ============ MICROSOFT OAUTH VIEWS ============
MICROSOFT_CLIENT_ID = 'YOUR_MICROSOFT_CLIENT_ID'
MICROSOFT_CLIENT_SECRET = 'YOUR_MICROSOFT_CLIENT_SECRET'
MICROSOFT_REDIRECT_URI = 'http://localhost:8000/auth/microsoft/callback/'

def microsoft_login(request):
    """Redirect to Microsoft OAuth page"""
    state = secrets.token_urlsafe(32)
    request.session['oauth_state'] = state
    
    params = {
        'client_id': MICROSOFT_CLIENT_ID,
        'redirect_uri': MICROSOFT_REDIRECT_URI,
        'response_type': 'code',
        'scope': 'openid email profile User.Read',
        'state': state
    }
    
    auth_url = 'https://login.microsoftonline.com/common/oauth2/v2.0/authorize?' + '&'.join([f"{k}={v}" for k, v in params.items()])
    return redirect(auth_url)

def microsoft_callback(request):
    """Handle Microsoft OAuth callback"""
    code = request.GET.get('code')
    state = request.GET.get('state')
    
    # Exchange code for token
    token_data = {
        'client_id': MICROSOFT_CLIENT_ID,
        'client_secret': MICROSOFT_CLIENT_SECRET,
        'code': code,
        'grant_type': 'authorization_code',
        'redirect_uri': MICROSOFT_REDIRECT_URI,
        'scope': 'openid email profile'
    }
    
    try:
        token_response = requests.post('https://login.microsoftonline.com/common/oauth2/v2.0/token', data=token_data)
        token_info = token_response.json()
        access_token = token_info.get('access_token')
        
        # Get user info
        user_info_response = requests.get(
            'https://graph.microsoft.com/v1.0/me',
            headers={'Authorization': f'Bearer {access_token}'}
        )
        user_info = user_info_response.json()
        
        email = user_info.get('mail') or user_info.get('userPrincipalName')
        name = user_info.get('displayName', email.split('@')[0] if email else 'Microsoft User')
        
        user, created = CustomUser.objects.get_or_create(
            email=email,
            defaults={
                'username': email,
                'first_name': name,
                'phone_number': email[:10] if email else '0000000000',
                'user_type': 'user'
            }
        )
        
        login(request, user)
        return redirect('/')
    except Exception as e:
        print(f"Microsoft OAuth error: {e}")
        return redirect('/login/')