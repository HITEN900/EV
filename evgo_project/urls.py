from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from accounts import views as account_views
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', account_views.home, name='home'),
    path('login/', TemplateView.as_view(template_name='login.html'), name='login'),
    path('register/', TemplateView.as_view(template_name='register.html'), name='register'),
    path('profile/', TemplateView.as_view(template_name='profile.html'), name='profile'),
    path('vehicle-register/', TemplateView.as_view(template_name='vehicle_register.html'), name='vehicle_register'),
    path('services/', TemplateView.as_view(template_name='services.html'), name='services'),
    path('travel/', TemplateView.as_view(template_name='travel.html'), name='travel'),
    
    # OAuth Routes
    path('auth/google/login/', account_views.google_login, name='google_login'),
    path('auth/google/callback/', account_views.google_callback, name='google_callback'),
    path('auth/apple/login/', account_views.apple_login, name='apple_login'),
    path('auth/apple/callback/', account_views.apple_callback, name='apple_callback'),
    path('auth/microsoft/login/', account_views.microsoft_login, name='microsoft_login'),
    path('auth/microsoft/callback/', account_views.microsoft_callback, name='microsoft_callback'),
    
    path('api/accounts/', include('accounts.urls')),
    path('api/rides/', include('rides.urls')),
    path('api/vehicles/', include('vehicles.urls')),
    path('api/payments/', include('payments.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)