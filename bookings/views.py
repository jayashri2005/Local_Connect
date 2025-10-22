from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from .models import Booking, BookingStatusHistory, RescheduleRequest
from services.models import ProviderService
from users.models import ServiceProvider
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST
from .models import Order, OrderItem


@login_required
def payment_stub(request, booking_id):
    """A simple payment stub to mark booking as paid (for development/testing)."""
    booking = get_object_or_404(Booking, id=booking_id, customer=request.user)

    if request.method == 'POST':
        # Mark booking as paid fully
        booking.advance_amount = booking.total_amount
        booking.remaining_amount = 0
        booking.payment_status = 'paid'
        booking.save()

        BookingStatusHistory.objects.create(
            booking=booking,
            status='paid',
            notes='Payment completed via stub',
            changed_by=request.user
        )

        messages.success(request, 'Payment recorded (stub).')
        return redirect('bookings:booking_detail', booking.id)

    context = {'booking': booking}
    return render(request, 'bookings/payment_stub.html', context)


@login_required
def booking_list(request):
    """Display user's bookings"""
    bookings = request.user.customer_bookings.all().order_by('-created_at')
    context = {
        'bookings': bookings,
    }
    return render(request, 'bookings/booking_list.html', context)


@login_required
def create_booking(request, provider_service_id):
    """Create a new booking"""
    provider_service = get_object_or_404(
        ProviderService, 
        id=provider_service_id,
        is_available=True,
        provider__status='approved'
    )
    # Prevent service providers from creating bookings with their provider account
    if hasattr(request.user, 'serviceprovider'):
        messages.error(request, 'Service provider accounts cannot create customer bookings. Please use a customer account.')
        return redirect('home')
    
    if request.method == 'POST':
        try:
            # Handle booking creation
            booking_date = request.POST.get('booking_date')
            booking_time = request.POST.get('booking_time')
            service_address = request.POST.get('service_address')
            customer_phone = request.POST.get('customer_phone')
            special_instructions = request.POST.get('special_instructions', '')
            duration_hours = int(request.POST.get('duration_hours', 1))
            
            if not all([booking_date, booking_time, service_address, customer_phone]):
                messages.error(request, 'Please fill in all required fields.')
                return redirect('services:service_detail', provider_service.service.id)
            
            # Calculate total amount
            total_amount = float(provider_service.final_price) * duration_hours
            
            booking = Booking.objects.create(
                customer=request.user,
                provider=provider_service.provider,
                provider_service=provider_service,
                service_name=provider_service.service.name,
                service_description=provider_service.custom_description or provider_service.service.description,
                service_price=provider_service.final_price,
                duration_hours=duration_hours,
                total_amount=total_amount,
                booking_date=booking_date,
                booking_time=booking_time,
                service_address=service_address,
                customer_phone=customer_phone,
                special_instructions=special_instructions,
            )
            
            # Create initial status history
            BookingStatusHistory.objects.create(
                booking=booking,
                status='pending',
                notes='Booking created by customer',
                changed_by=request.user
            )
            
            messages.success(request, 'Your booking has been created successfully! The provider will confirm it soon.')
            return redirect('bookings:booking_detail', booking.id)
            
        except Exception as e:
            messages.error(request, f'Error creating booking: {str(e)}')
            return redirect('services:service_detail', provider_service.service.id)
    
    context = {
        'provider_service': provider_service,
    }
    return render(request, 'bookings/create_booking.html', context)


@login_required
def booking_detail(request, booking_id):
    """Display booking details"""
    booking = get_object_or_404(Booking, id=booking_id)
    
    # Check if user has permission to view this booking
    if booking.customer != request.user and booking.provider.user != request.user:
        messages.error(request, 'You do not have permission to view this booking.')
        return redirect('home')
    
    context = {
        'booking': booking,
    }
    return render(request, 'bookings/booking_detail.html', context)


@login_required
def edit_booking(request, booking_id):
    """Edit a booking (only if status is pending)"""
    booking = get_object_or_404(Booking, id=booking_id, customer=request.user)
    
    if booking.status != 'pending':
        messages.error(request, 'You can only edit pending bookings.')
        return redirect('bookings:booking_detail', booking.id)
    
    if request.method == 'POST':
        # Handle booking update
        booking.booking_date = request.POST.get('booking_date', booking.booking_date)
        booking.booking_time = request.POST.get('booking_time', booking.booking_time)
        booking.service_address = request.POST.get('service_address', booking.service_address)
        booking.customer_phone = request.POST.get('customer_phone', booking.customer_phone)
        booking.special_instructions = request.POST.get('special_instructions', booking.special_instructions)
        booking.duration_hours = int(request.POST.get('duration_hours', booking.duration_hours))
        
        # Recalculate total amount
        booking.total_amount = float(booking.service_price) * booking.duration_hours
        booking.remaining_amount = booking.total_amount - booking.advance_amount
        
        booking.save()
        
        messages.success(request, 'Your booking has been updated successfully!')
        return redirect('bookings:booking_detail', booking.id)
    
    context = {
        'booking': booking,
    }
    return render(request, 'bookings/edit_booking.html', context)


@login_required
def cancel_booking(request, booking_id):
    """Cancel a booking"""
    booking = get_object_or_404(Booking, id=booking_id, customer=request.user)
    
    if booking.status in ['completed', 'cancelled']:
        messages.error(request, 'This booking cannot be cancelled.')
        return redirect('bookings:booking_detail', booking.id)
    
    if request.method == 'POST':
        booking.status = 'cancelled'
        booking.save()
        
        # Create status history
        BookingStatusHistory.objects.create(
            booking=booking,
            status='cancelled',
            notes='Booking cancelled by customer',
            changed_by=request.user
        )
        
        messages.success(request, 'Your booking has been cancelled successfully.')
        return redirect('bookings:booking_list')
    
    context = {
        'booking': booking,
    }
    return render(request, 'bookings/cancel_booking.html', context)


@login_required
def provider_booking_list(request):
    """Display provider's bookings"""
    if not hasattr(request.user, 'serviceprovider'):
        messages.warning(request, 'You need to register as a service provider first.')
        return redirect('users:become_provider')
    
    provider = request.user.serviceprovider
    bookings = provider.provider_bookings.all().order_by('-created_at')
    
    context = {
        'bookings': bookings,
        'provider': provider,
    }
    return render(request, 'bookings/provider_booking_list.html', context)


@login_required
def confirm_booking(request, booking_id):
    """Confirm a booking (provider action)"""
    if not hasattr(request.user, 'serviceprovider'):
        messages.warning(request, 'You need to register as a service provider first.')
        return redirect('users:become_provider')
    # Load booking then validate provider ownership and status with clearer messages
    try:
        booking = Booking.objects.get(id=booking_id)
    except Booking.DoesNotExist:
        messages.error(request, 'Booking not found.')
        return redirect('users:provider_dashboard')

    if booking.provider != request.user.serviceprovider:
        messages.error(request, 'You do not have permission to confirm this booking.')
        return redirect('users:provider_dashboard')

    if booking.status != 'pending':
        messages.error(request, 'Only pending bookings can be confirmed.')
        return redirect('bookings:provider_booking_list')
    
    if request.method == 'POST':
        booking.status = 'confirmed'
        booking.confirmed_at = timezone.now()
        booking.save()
        
        # Create status history
        BookingStatusHistory.objects.create(
            booking=booking,
            status='confirmed',
            notes='Booking confirmed by provider',
            changed_by=request.user
        )
        
        messages.success(request, 'Booking confirmed successfully!')
        return redirect('bookings:provider_booking_list')
    
    context = {
        'booking': booking,
    }
    return render(request, 'bookings/confirm_booking.html', context)


@login_required
def start_booking(request, booking_id):
    """Start a booking (provider action)"""
    if not hasattr(request.user, 'serviceprovider'):
        messages.warning(request, 'You need to register as a service provider first.')
        return redirect('users:become_provider')
    try:
        booking = Booking.objects.get(id=booking_id)
    except Booking.DoesNotExist:
        messages.error(request, 'Booking not found.')
        return redirect('users:provider_dashboard')

    if booking.provider != request.user.serviceprovider:
        messages.error(request, 'You do not have permission to start this booking.')
        return redirect('users:provider_dashboard')

    if booking.status != 'confirmed':
        messages.error(request, 'Only confirmed bookings can be started.')
        return redirect('bookings:provider_booking_list')
    
    if request.method == 'POST':
        booking.status = 'in_progress'
        booking.save()
        
        # Create status history
        BookingStatusHistory.objects.create(
            booking=booking,
            status='in_progress',
            notes='Service started by provider',
            changed_by=request.user
        )
        
        messages.success(request, 'Service started successfully!')
        return redirect('bookings:provider_booking_list')
    
    context = {
        'booking': booking,
    }
    return render(request, 'bookings/start_booking.html', context)


@login_required
def complete_booking(request, booking_id):
    """Complete a booking (provider action)"""
    if not hasattr(request.user, 'serviceprovider'):
        messages.warning(request, 'You need to register as a service provider first.')
        return redirect('users:become_provider')
    try:
        booking = Booking.objects.get(id=booking_id)
    except Booking.DoesNotExist:
        messages.error(request, 'Booking not found.')
        return redirect('users:provider_dashboard')

    if booking.provider != request.user.serviceprovider:
        messages.error(request, 'You do not have permission to complete this booking.')
        return redirect('users:provider_dashboard')

    if booking.status != 'in_progress':
        messages.error(request, 'Only in-progress bookings can be completed.')
        return redirect('bookings:provider_booking_list')
    
    if request.method == 'POST':
        booking.status = 'completed'
        booking.completed_at = timezone.now()
        # If remaining amount is zero or negative, mark payment as paid
        if booking.remaining_amount is not None and float(booking.remaining_amount) <= 0:
            booking.payment_status = 'paid'
        booking.save()
        
        # Create status history
        BookingStatusHistory.objects.create(
            booking=booking,
            status='completed',
            notes='Service completed by provider',
            changed_by=request.user
        )
        
        messages.success(request, 'Service completed successfully!')
        return redirect('bookings:provider_booking_list')
    
    context = {
        'booking': booking,
    }
    return render(request, 'bookings/complete_booking.html', context)


@login_required
def booking_history(request):
    """Display user's booking history"""
    bookings = request.user.customer_bookings.all().order_by('-created_at')
    context = {
        'bookings': bookings,
    }
    return render(request, 'bookings/booking_history.html', context)


@login_required
def provider_booking_history(request):
    """Display provider's booking history"""
    if not hasattr(request.user, 'serviceprovider'):
        messages.warning(request, 'You need to register as a service provider first.')
        return redirect('users:become_provider')
    
    provider = request.user.serviceprovider
    bookings = provider.provider_bookings.all().order_by('-created_at')
    
    context = {
        'bookings': bookings,
        'provider': provider,
    }
    return render(request, 'bookings/provider_booking_history.html', context)


@login_required
def booking_calendar(request):
    """Display booking calendar for users"""
    bookings = request.user.customer_bookings.all().order_by('booking_date', 'booking_time')
    context = {
        'bookings': bookings,
    }
    return render(request, 'bookings/booking_calendar.html', context)


@login_required
def provider_booking_calendar(request):
    """Display booking calendar for providers"""
    if not hasattr(request.user, 'serviceprovider'):
        messages.warning(request, 'You need to register as a service provider first.')
        return redirect('users:become_provider')
    
    provider = request.user.serviceprovider
    bookings = provider.provider_bookings.all().order_by('booking_date', 'booking_time')
    
    context = {
        'bookings': bookings,
        'provider': provider,
    }
    return render(request, 'bookings/provider_booking_calendar.html', context)


@login_required
def request_reschedule(request, booking_id):
    """Request to reschedule a booking"""
    booking = get_object_or_404(Booking, id=booking_id, customer=request.user)
    
    if booking.status not in ['pending', 'confirmed']:
        messages.error(request, 'This booking cannot be rescheduled.')
        return redirect('bookings:booking_detail', booking.id)
    
    if request.method == 'POST':
        requested_date = request.POST.get('requested_date')
        requested_time = request.POST.get('requested_time')
        reason = request.POST.get('reason')
        
        reschedule_request = RescheduleRequest.objects.create(
            booking=booking,
            requested_date=requested_date,
            requested_time=requested_time,
            reason=reason,
            requested_by=request.user
        )
        
        messages.success(request, 'Reschedule request submitted successfully!')
        return redirect('bookings:booking_detail', booking.id)
    
    context = {
        'booking': booking,
    }
    return render(request, 'bookings/request_reschedule.html', context)


@login_required
def create_order(request, provider_service_id):
    """Create a simple single-item order (like a food order) from a provider service."""
    provider_service = get_object_or_404(ProviderService, id=provider_service_id, is_available=True)

    # Prevent providers from ordering from themselves
    if hasattr(request.user, 'serviceprovider') and request.user.serviceprovider == provider_service.provider:
        messages.error(request, 'Providers cannot place orders with their own services.')
        return redirect('services:service_detail', provider_service.id)

    if request.method == 'POST':
        qty = int(request.POST.get('quantity', 1))
        unit_price = provider_service.final_price
        total = float(unit_price) * qty

        order = Order.objects.create(
            customer=request.user,
            provider=provider_service.provider,
            total_amount=total
        )

        OrderItem.objects.create(
            order=order,
            provider_service=provider_service,
            name=provider_service.service.name,
            quantity=qty,
            unit_price=unit_price,
        )

        messages.success(request, 'Order placed successfully!')
        return redirect('bookings:order_detail', order.id)

    return render(request, 'bookings/create_order.html', {'provider_service': provider_service})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    # Permission: customer, provider, or assigned delivery person can view
    if request.user != order.customer and (not hasattr(request.user, 'serviceprovider') or request.user.serviceprovider != order.provider) and request.user != order.delivery_person:
        messages.error(request, 'You do not have permission to view this order.')
        return redirect('home')

    return render(request, 'bookings/order_detail.html', {'order': order})


@login_required
@require_POST
def assign_delivery(request, order_id):
    """Assign a delivery person (by username) to an order — provider action."""
    order = get_object_or_404(Order, id=order_id)
    if not hasattr(request.user, 'serviceprovider') or request.user.serviceprovider != order.provider:
        messages.error(request, 'Only the provider can assign delivery persons.')
        return redirect('bookings:order_detail', order.id)

    username = request.POST.get('delivery_username')
    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        messages.error(request, 'Delivery user not found.')
        return redirect('bookings:order_detail', order.id)

    order.delivery_person = user
    order.status = 'accepted'
    order.save()

    messages.success(request, f'Delivery person {username} assigned.')
    return redirect('bookings:order_detail', order.id)


@login_required
def approve_reschedule(request, reschedule_id):
    """Approve a reschedule request (provider action)"""
    if not hasattr(request.user, 'serviceprovider'):
        messages.warning(request, 'You need to register as a service provider first.')
        return redirect('users:become_provider')
    
    reschedule_request = get_object_or_404(
        RescheduleRequest, 
        id=reschedule_id,
        booking__provider=request.user.serviceprovider,
        status='pending'
    )
    
    if request.method == 'POST':
        reschedule_request.status = 'approved'
        reschedule_request.responded_at = timezone.now()
        reschedule_request.response_notes = request.POST.get('response_notes', '')
        reschedule_request.save()
        
        # Update booking date and time
        booking = reschedule_request.booking
        booking.booking_date = reschedule_request.requested_date
        booking.booking_time = reschedule_request.requested_time
        booking.save()
        
        # Create status history
        BookingStatusHistory.objects.create(
            booking=booking,
            status='rescheduled',
            notes=f'Booking rescheduled to {reschedule_request.requested_date}',
            changed_by=request.user
        )
        
        messages.success(request, 'Reschedule request approved successfully!')
        return redirect('bookings:provider_booking_list')
    
    context = {
        'reschedule_request': reschedule_request,
    }
    return render(request, 'bookings/approve_reschedule.html', context)


@login_required
def reject_reschedule(request, reschedule_id):
    """Reject a reschedule request (provider action)"""
    if not hasattr(request.user, 'serviceprovider'):
        messages.warning(request, 'You need to register as a service provider first.')
        return redirect('users:become_provider')
    
    reschedule_request = get_object_or_404(
        RescheduleRequest, 
        id=reschedule_id,
        booking__provider=request.user.serviceprovider,
        status='pending'
    )
    
    if request.method == 'POST':
        reschedule_request.status = 'rejected'
        reschedule_request.responded_at = timezone.now()
        reschedule_request.response_notes = request.POST.get('response_notes', '')
        reschedule_request.save()
        
        messages.success(request, 'Reschedule request rejected.')
        return redirect('bookings:provider_booking_list')
    
    context = {
        'reschedule_request': reschedule_request,
    }
    return render(request, 'bookings/reject_reschedule.html', context)