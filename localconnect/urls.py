"""
URL configuration for localconnect project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView
from services.views import homepage_highlights
from django.db.models import Count, Avg
from django.shortcuts import render
from services.models import ProviderService

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', homepage_highlights, name='home'),
    path('users/', include('users.urls')),
    path('services/', include('services.urls')),
    path('bookings/', include('bookings.urls')),
    path('reviews/', include('reviews.urls')),
    path('contact/', include('contact.urls')),
]

# Serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])

def homepage_highlights(request):
    # Most booked services (top 5)
    top_services = (
        ProviderService.objects
        .filter(is_available=True, provider__status='approved')
        .annotate(total_bookings=Count('bookings'))
        .order_by('-total_bookings')[:5]
    )
    # Top-rated services (provider average rating)
    top_rated_services = (
        ProviderService.objects
        .filter(is_available=True, provider__status='approved')
        .annotate(avg_rating=Avg('provider__rating'))
        .order_by('-avg_rating')[:5]
    )
    # Recently added services
    recent_services = (
        ProviderService.objects
        .filter(is_available=True, provider__status='approved')
        .order_by('-created_at')[:5]
    )
    context = {
        'top_services': top_services,
        'top_rated_services': top_rated_services,
        'recent_services': recent_services,
    }
    return render(request, 'home.html', context)