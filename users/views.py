from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import UserProfile, ServiceProvider
from .forms import UserRegistrationForm, UserProfileForm, ServiceProviderForm, ServiceProviderProfileForm
from .models import DeliveryPerson
from django.views.decorators.http import require_POST
from django.contrib.auth.models import User


def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}! You can now log in.')
            return redirect('users:login')
    else:
        form = UserRegistrationForm()
    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {username}!')
            return redirect('users:dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'users/login.html')


def provider_login_view(request):
    """Login endpoint for providers; redirects to provider dashboard on success."""
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None and hasattr(user, 'serviceprovider'):
            login(request, user)
            messages.success(request, f'Welcome back, {username}!')
            return redirect('users:provider_dashboard')
        else:
            messages.error(request, 'Invalid provider credentials or not a provider account.')
    return render(request, 'users/provider_login.html')


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


@login_required
def user_dashboard(request):
    user = request.user
    recent_bookings = user.customer_bookings.all().order_by('-created_at')[:5]
    total_bookings = user.customer_bookings.count()
    pending_bookings = user.customer_bookings.filter(status='pending').count()
    completed_bookings = user.customer_bookings.filter(status='completed').count()
    
    # Get all reviews given by the user
    reviews_given = getattr(user, 'reviews_given', []).count() if hasattr(user, 'reviews_given') else 0
    
    try:
        profile = user.userprofile
    except:
        profile = None
        
    context = {
        'user': user,
        'profile': profile,
        'recent_bookings': recent_bookings,
        'total_bookings': total_bookings,
        'pending_bookings': pending_bookings,
        'completed_bookings': completed_bookings,
        'reviews_given': reviews_given,
    }
    return render(request, 'users/dashboard.html', context)


@login_required
def profile(request):
    user = request.user
    try:
        profile = user.userprofile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=user)
    
    return render(request, 'users/profile.html', {'profile': profile})


@login_required
def edit_profile(request):
    user = request.user
    try:
        profile = user.userprofile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=user)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('users:profile')
    else:
        form = UserProfileForm(instance=profile)
    
    return render(request, 'users/edit_profile.html', {'form': form})


@login_required
def become_provider(request):
    if hasattr(request.user, 'serviceprovider'):
        messages.info(request, 'You are already a service provider!')
        return redirect('users:provider_dashboard')
    
    if request.method == 'POST':
        form = ServiceProviderForm(request.POST, request.FILES)
        if form.is_valid():
            provider = form.save(commit=False)
            provider.user = request.user
            provider.save()
            messages.success(request, 'Your provider application has been submitted! It will be reviewed soon.')
            return redirect('users:provider_dashboard')
    else:
        form = ServiceProviderForm()
    
    return render(request, 'users/become_provider.html', {'form': form})


@login_required
def provider_dashboard(request):
    if not hasattr(request.user, 'serviceprovider'):
        messages.warning(request, 'You need to register as a service provider first.')
        return redirect('users:become_provider')
    
    provider = request.user.serviceprovider
    recent_bookings = provider.provider_bookings.all()[:5]
    total_bookings = provider.provider_bookings.count()
    pending_bookings = provider.provider_bookings.filter(status='pending').count()
    
    context = {
        'provider': provider,
        'recent_bookings': recent_bookings,
        'total_bookings': total_bookings,
        'pending_bookings': pending_bookings,
    }
    return render(request, 'users/provider_dashboard.html', context)


@login_required
@require_POST
def add_delivery_person(request):
    """Add an existing user as a delivery person for the provider."""
    if not hasattr(request.user, 'serviceprovider'):
        messages.error(request, 'You need a provider account to add delivery people.')
        return redirect('users:become_provider')

    username = request.POST.get('username')
    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        messages.error(request, 'User not found.')
        return redirect('users:provider_dashboard')

    provider = request.user.serviceprovider
    # Create or update delivery person record
    dp, created = DeliveryPerson.objects.get_or_create(user=user, provider=provider)
    if created:
        messages.success(request, f'{username} added as a delivery person.')
    else:
        messages.info(request, f'{username} is already a delivery person for your business.')

    return redirect('users:provider_dashboard')


@login_required
def provider_profile(request):
    if not hasattr(request.user, 'serviceprovider'):
        messages.warning(request, 'You need to register as a service provider first.')
        return redirect('users:become_provider')
    
    provider = request.user.serviceprovider
    return render(request, 'users/provider_profile.html', {'provider': provider})


@login_required
def edit_provider_profile(request):
    if not hasattr(request.user, 'serviceprovider'):
        messages.warning(request, 'You need to register as a service provider first.')
        return redirect('users:become_provider')
    
    provider = request.user.serviceprovider
    
    if request.method == 'POST':
        form = ServiceProviderProfileForm(request.POST, request.FILES, instance=provider)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your provider profile has been updated successfully!')
            return redirect('users:provider_profile')
    else:
        form = ServiceProviderProfileForm(instance=provider)
    
    return render(request, 'users/edit_provider_profile.html', {'form': form})


@login_required
def change_password(request):
    if request.method == 'POST':
        current_password = request.POST['current_password']
        new_password = request.POST['new_password']
        confirm_password = request.POST['confirm_password']
        
        user = request.user
        if user.check_password(current_password):
            if new_password == confirm_password:
                user.set_password(new_password)
                user.save()
                messages.success(request, 'Your password has been changed successfully!')
                return redirect('users:profile')
            else:
                messages.error(request, 'New passwords do not match.')
        else:
            messages.error(request, 'Current password is incorrect.')
    
    return render(request, 'users/change_password.html')


@login_required
def delete_account(request):
    if request.method == 'POST':
        user = request.user
        user.delete()
        messages.success(request, 'Your account has been deleted successfully.')
        return redirect('home')
    
    return render(request, 'users/delete_account.html')