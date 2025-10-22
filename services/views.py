from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q, Avg, Count
from django.contrib import messages
from .models import ServiceCategory, Service, ProviderService, ServiceImage, ProviderServiceImage
from users.models import ServiceProvider



def service_list(request):
    """Display all available services with filtering and search"""
    # Ensure a consistent ordering so pagination is stable
    services = Service.objects.filter(is_active=True).select_related('category').order_by('name')
    categories = ServiceCategory.objects.filter(is_active=True)
    
    # Filtering
    category_id = request.GET.get('category')
    if category_id:
        # Support both numeric category ids and category names passed in querystring
        try:
            # if category is numeric id
            cid = int(category_id)
            services = services.filter(category_id=cid)
        except (TypeError, ValueError):
            # otherwise treat it as category name
            services = services.filter(category__name__iexact=category_id)
    
    search_query = request.GET.get('search')
    if search_query:
        services = services.filter(
            Q(name__icontains=search_query) | 
            Q(description__icontains=search_query) |
            Q(category__name__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(services, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'categories': categories,
        'selected_category': category_id,
        'search_query': search_query,
    }
    return render(request, 'services/service_list.html', context)


def service_list_by_category(request, category_id):
    """Display services filtered by category"""
    category = get_object_or_404(ServiceCategory, id=category_id, is_active=True)
    # Order services for consistent pagination and display
    services = Service.objects.filter(category=category, is_active=True).order_by('name')
    
    # Pagination
    paginator = Paginator(services, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'category': category,
        # include categories and selected_category so the included service_list.html renders filters correctly
        'categories': ServiceCategory.objects.filter(is_active=True),
        'selected_category': str(category.id),
        'search_query': '',
    }
    return render(request, 'services/service_list_by_category.html', context)


def service_search(request):
    """Handle service search functionality"""
    query = request.GET.get('q', '')
    category = request.GET.get('category', '')
    location = request.GET.get('location', '')
    
    services = Service.objects.filter(is_active=True).select_related('category').order_by('name')
    
    if query:
        services = services.filter(
            Q(name__icontains=query) | 
            Q(description__icontains=query)
        )
    
    if category:
        services = services.filter(category__name__icontains=category)
    
    # Pagination
    paginator = Paginator(services, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'query': query,
        'category': category,
        'location': location,
    }
    return render(request, 'services/service_search.html', context)


def service_detail(request, service_id):
    """Display detailed information about a service"""
    service = get_object_or_404(Service, id=service_id, is_active=True)
    # Available providers
    provider_services = ProviderService.objects.filter(
        service=service,
        is_available=True,
        provider__status='approved',
        provider__availability_status=True
    ).select_related('provider').prefetch_related('images')

    # Unavailable providers (not currently available or not approved)
    unavailable_providers = ProviderService.objects.filter(
        service=service
    ).exclude(id__in=provider_services.values_list('id', flat=True)).select_related('provider')
    
    context = {
        'service': service,
        'provider_services': provider_services,
        'unavailable_providers': unavailable_providers,
    }
    return render(request, 'services/service_detail.html', context)


def provider_services(request, provider_id):
    """Display all services offered by a specific provider"""
    provider = get_object_or_404(ServiceProvider, id=provider_id, status='approved')
    provider_services = ProviderService.objects.filter(
        provider=provider, 
        is_available=True
    ).select_related('service').prefetch_related('images')
    
    context = {
        'provider': provider,
        'provider_services': provider_services,
    }
    return render(request, 'services/provider_services.html', context)


def provider_service_detail(request, provider_id, service_id):
    """Display detailed information about a provider's specific service"""
    provider = get_object_or_404(ServiceProvider, id=provider_id, status='approved')
    provider_service = get_object_or_404(
        ProviderService, 
        provider=provider, 
        service_id=service_id,
        is_available=True
    )
    
    context = {
        'provider': provider,
        'provider_service': provider_service,
    }
    return render(request, 'services/provider_service_detail.html', context)


@login_required
def my_services(request):
    """Display services offered by the current user as a provider"""
    if not hasattr(request.user, 'serviceprovider'):
        messages.warning(request, 'You need to register as a service provider first.')
        return redirect('users:become_provider')
    
    provider = request.user.serviceprovider
    provider_services = ProviderService.objects.filter(provider=provider).select_related('service')
    
    context = {
        'provider': provider,
        'provider_services': provider_services,
    }
    return render(request, 'services/my_services.html', context)


@login_required
def add_provider_service(request):
    """Add a new service to provider's offerings"""
    if not hasattr(request.user, 'serviceprovider'):
        messages.warning(request, 'You need to register as a service provider first.')
        return redirect('users:become_provider')
    
    if request.method == 'POST':
        # Handle form submission
        service_id = request.POST.get('service')
        custom_price = request.POST.get('custom_price')
        custom_description = request.POST.get('custom_description')
        
        if service_id:
            service = get_object_or_404(Service, id=service_id)
            provider = request.user.serviceprovider
            
            provider_service, created = ProviderService.objects.get_or_create(
                provider=provider,
                service=service,
                defaults={
                    'custom_price': custom_price,
                    'custom_description': custom_description,
                }
            )
            
            if created:
                messages.success(request, f'Successfully added {service.name} to your services!')
            else:
                messages.info(request, f'{service.name} is already in your services.')
            
            return redirect('services:my_services')
    
    services = Service.objects.filter(is_active=True)
    context = {
        'services': services,
    }
    return render(request, 'services/add_provider_service.html', context)


def edit_provider_service(request, provider_service_id):
    """Edit a provider service"""
    if not hasattr(request.user, 'serviceprovider'):
        messages.warning(request, 'You need to register as a service provider first.')
        return redirect('users:become_provider')
    
    provider_service = get_object_or_404(
        ProviderService, 
        id=provider_service_id, 
        provider=request.user.serviceprovider
    )
    
    if request.method == 'POST':
        # Handle form submission
        custom_price = request.POST.get('custom_price')
        custom_description = request.POST.get('custom_description')
        is_available = request.POST.get('is_available') == 'on'
        
        provider_service.custom_price = custom_price
        provider_service.custom_description = custom_description
        provider_service.is_available = is_available
        provider_service.save()
        
        messages.success(request, f'Successfully updated {provider_service.service.name}!')
        return redirect('services:my_services')
    
    context = {
        'provider_service': provider_service,
    }
    return render(request, 'services/edit_provider_service.html', context)


def delete_provider_service(request, provider_service_id):
    """Delete a provider service"""
    if not hasattr(request.user, 'serviceprovider'):
        messages.warning(request, 'You need to register as a service provider first.')
        return redirect('users:become_provider')
    
    provider_service = get_object_or_404(
        ProviderService, 
        id=provider_service_id, 
        provider=request.user.serviceprovider
    )
    
    if request.method == 'POST':
        service_name = provider_service.service.name
        provider_service.delete()
        messages.success(request, f'Successfully removed {service_name} from your services!')
        return redirect('services:my_services')
    
    context = {
        'provider_service': provider_service,
    }
    return render(request, 'services/delete_provider_service.html', context)


def manage_services(request):
    """Manage services (admin only for now)"""
    services = Service.objects.filter(is_active=True)
    context = {
        'services': services,
    }
    return render(request, 'services/manage_services.html', context)


def create_service(request):
    """Create a new service (admin only for now)"""
    if request.method == 'POST':
        # Handle form submission
        name = request.POST.get('name')
        description = request.POST.get('description')
        category_id = request.POST.get('category')
        base_price = request.POST.get('base_price')
        price_unit = request.POST.get('price_unit')
        duration_hours = request.POST.get('duration_hours')
        
        if name and description and category_id and base_price:
            category = get_object_or_404(ServiceCategory, id=category_id)
            service = Service.objects.create(
                name=name,
                description=description,
                category=category,
                base_price=base_price,
                price_unit=price_unit or 'per hour',
                duration_hours=int(duration_hours) if duration_hours else 1
            )
            messages.success(request, f'Successfully created service: {service.name}!')
            return redirect('services:manage_services')
    
    categories = ServiceCategory.objects.filter(is_active=True)
    context = {
        'categories': categories,
    }
    return render(request, 'services/create_service.html', context)


def edit_service(request, service_id):
    """Edit a service (admin only for now)"""
    service = get_object_or_404(Service, id=service_id)
    
    if request.method == 'POST':
        # Handle form submission
        service.name = request.POST.get('name', service.name)
        service.description = request.POST.get('description', service.description)
        category_id = request.POST.get('category')
        if category_id:
            service.category = get_object_or_404(ServiceCategory, id=category_id)
        service.base_price = request.POST.get('base_price', service.base_price)
        service.price_unit = request.POST.get('price_unit', service.price_unit)
        service.duration_hours = int(request.POST.get('duration_hours', service.duration_hours))
        service.save()
        
        messages.success(request, f'Successfully updated service: {service.name}!')
        return redirect('services:manage_services')
    
    categories = ServiceCategory.objects.filter(is_active=True)
    context = {
        'service': service,
        'categories': categories,
    }
    return render(request, 'services/edit_service.html', context)


def delete_service(request, service_id):
    """Delete a service (admin only for now)"""
    service = get_object_or_404(Service, id=service_id)
    
    if request.method == 'POST':
        service_name = service.name
        service.delete()
        messages.success(request, f'Successfully deleted service: {service_name}!')
        return redirect('services:manage_services')
    
    context = {
        'service': service,
    }
    return render(request, 'services/delete_service.html', context)


def category_list(request):
    """Display all service categories"""
    categories = ServiceCategory.objects.filter(is_active=True)
    
    context = {
        'categories': categories,
    }
    return render(request, 'services/category_list.html', context)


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