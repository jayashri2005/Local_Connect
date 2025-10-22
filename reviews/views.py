from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from .models import Review, ReviewImage, ReviewResponse, ReviewHelpful, ProviderRating
from bookings.models import Booking
from services.models import ProviderService
from users.models import ServiceProvider


def review_list(request):
    """Display all public reviews"""
    reviews = Review.objects.filter(is_public=True).select_related('customer', 'provider', 'booking').order_by('-created_at')
    
    # Pagination
    paginator = Paginator(reviews, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'reviews/review_list.html', context)


@login_required
def create_review(request, booking_id):
    """Create a review for a completed booking"""
    booking = get_object_or_404(Booking, id=booking_id, customer=request.user)
    
    # Check if booking is completed and review doesn't exist
    if booking.status != 'completed':
        messages.error(request, 'You can only review completed bookings.')
        return redirect('bookings:booking_detail', booking.id)
    
    if hasattr(booking, 'review'):
        messages.info(request, 'You have already reviewed this booking.')
        return redirect('reviews:review_detail', booking.review.id)
    
    if request.method == 'POST':
        rating = int(request.POST.get('rating'))
        title = request.POST.get('title')
        comment = request.POST.get('comment')
        quality_rating = int(request.POST.get('quality_rating', rating))
        timeliness_rating = int(request.POST.get('timeliness_rating', rating))
        communication_rating = int(request.POST.get('communication_rating', rating))
        value_rating = int(request.POST.get('value_rating', rating))
        is_anonymous = request.POST.get('is_anonymous') == 'on'
        
        review = Review.objects.create(
            booking=booking,
            customer=request.user,
            provider=booking.provider,
            provider_service=booking.provider_service,
            rating=rating,
            title=title,
            comment=comment,
            quality_rating=quality_rating,
            timeliness_rating=timeliness_rating,
            communication_rating=communication_rating,
            value_rating=value_rating,
            is_anonymous=is_anonymous
        )
        
        # Update provider rating
        update_provider_rating(booking.provider)
        
        messages.success(request, 'Thank you for your review!')
        return redirect('reviews:review_detail', review.id)
    
    context = {
        'booking': booking,
    }
    return render(request, 'reviews/create_review.html', context)


def review_detail(request, review_id):
    """Display detailed review"""
    review = get_object_or_404(Review, id=review_id, is_public=True)
    
    context = {
        'review': review,
    }
    return render(request, 'reviews/review_detail.html', context)


@login_required
def edit_review(request, review_id):
    """Edit a review"""
    review = get_object_or_404(Review, id=review_id, customer=request.user)
    
    if request.method == 'POST':
        review.rating = int(request.POST.get('rating', review.rating))
        review.title = request.POST.get('title', review.title)
        review.comment = request.POST.get('comment', review.comment)
        review.quality_rating = int(request.POST.get('quality_rating', review.quality_rating))
        review.timeliness_rating = int(request.POST.get('timeliness_rating', review.timeliness_rating))
        review.communication_rating = int(request.POST.get('communication_rating', review.communication_rating))
        review.value_rating = int(request.POST.get('value_rating', review.value_rating))
        review.is_anonymous = request.POST.get('is_anonymous') == 'on'
        review.save()
        
        # Update provider rating
        update_provider_rating(review.provider)
        
        messages.success(request, 'Your review has been updated successfully!')
        return redirect('reviews:review_detail', review.id)
    
    context = {
        'review': review,
    }
    return render(request, 'reviews/edit_review.html', context)


@login_required
def delete_review(request, review_id):
    """Delete a review"""
    review = get_object_or_404(Review, id=review_id, customer=request.user)
    
    if request.method == 'POST':
        provider = review.provider
        review.delete()
        
        # Update provider rating
        update_provider_rating(provider)
        
        messages.success(request, 'Your review has been deleted successfully!')
        return redirect('reviews:my_reviews')
    
    context = {
        'review': review,
    }
    return render(request, 'reviews/delete_review.html', context)


def provider_reviews(request, provider_id):
    """Display all reviews for a specific provider"""
    provider = get_object_or_404(ServiceProvider, id=provider_id, status='approved')
    reviews = Review.objects.filter(
        provider=provider, 
        is_public=True
    ).select_related('customer', 'booking').order_by('-created_at')
    
    # Pagination
    paginator = Paginator(reviews, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'provider': provider,
        'page_obj': page_obj,
    }
    return render(request, 'reviews/provider_reviews.html', context)


def provider_service_reviews(request, provider_id, service_id):
    """Display reviews for a specific provider's service"""
    provider = get_object_or_404(ServiceProvider, id=provider_id, status='approved')
    provider_service = get_object_or_404(
        ProviderService, 
        provider=provider, 
        service_id=service_id
    )
    
    reviews = Review.objects.filter(
        provider=provider,
        provider_service=provider_service,
        is_public=True
    ).select_related('customer', 'booking').order_by('-created_at')
    
    # Pagination
    paginator = Paginator(reviews, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'provider': provider,
        'provider_service': provider_service,
        'page_obj': page_obj,
    }
    return render(request, 'reviews/provider_service_reviews.html', context)


@login_required
def respond_to_review(request, review_id):
    """Respond to a review (provider action)"""
    if not hasattr(request.user, 'serviceprovider'):
        messages.warning(request, 'You need to register as a service provider first.')
        return redirect('users:become_provider')
    
    review = get_object_or_404(Review, id=review_id, provider=request.user.serviceprovider)
    
    if hasattr(review, 'response'):
        messages.info(request, 'You have already responded to this review.')
        return redirect('reviews:review_detail', review.id)
    
    if request.method == 'POST':
        response_text = request.POST.get('response_text')
        
        ReviewResponse.objects.create(
            review=review,
            provider=request.user.serviceprovider,
            response_text=response_text
        )
        
        messages.success(request, 'Your response has been posted successfully!')
        return redirect('reviews:review_detail', review.id)
    
    context = {
        'review': review,
    }
    return render(request, 'reviews/respond_to_review.html', context)


@login_required
def edit_review_response(request, response_id):
    """Edit a review response (provider action)"""
    if not hasattr(request.user, 'serviceprovider'):
        messages.warning(request, 'You need to register as a service provider first.')
        return redirect('users:become_provider')
    
    response = get_object_or_404(
        ReviewResponse, 
        id=response_id, 
        provider=request.user.serviceprovider
    )
    
    if request.method == 'POST':
        response.response_text = request.POST.get('response_text', response.response_text)
        response.save()
        
        messages.success(request, 'Your response has been updated successfully!')
        return redirect('reviews:review_detail', response.review.id)
    
    context = {
        'response': response,
    }
    return render(request, 'reviews/edit_review_response.html', context)


@login_required
def delete_review_response(request, response_id):
    """Delete a review response (provider action)"""
    if not hasattr(request.user, 'serviceprovider'):
        messages.warning(request, 'You need to register as a service provider first.')
        return redirect('users:become_provider')
    
    response = get_object_or_404(
        ReviewResponse, 
        id=response_id, 
        provider=request.user.serviceprovider
    )
    
    if request.method == 'POST':
        review_id = response.review.id
        response.delete()
        
        messages.success(request, 'Your response has been deleted successfully!')
        return redirect('reviews:review_detail', review_id)
    
    context = {
        'response': response,
    }
    return render(request, 'reviews/delete_review_response.html', context)


@login_required
def mark_review_helpful(request, review_id):
    """Mark a review as helpful"""
    review = get_object_or_404(Review, id=review_id, is_public=True)
    
    if request.method == 'POST':
        helpful_vote, created = ReviewHelpful.objects.get_or_create(
            review=review,
            user=request.user,
            defaults={'is_helpful': True}
        )
        
        if not created:
            helpful_vote.is_helpful = True
            helpful_vote.save()
        
        return JsonResponse({'success': True, 'helpful': True})
    
    return JsonResponse({'success': False})


@login_required
def mark_review_not_helpful(request, review_id):
    """Mark a review as not helpful"""
    review = get_object_or_404(Review, id=review_id, is_public=True)
    
    if request.method == 'POST':
        helpful_vote, created = ReviewHelpful.objects.get_or_create(
            review=review,
            user=request.user,
            defaults={'is_helpful': False}
        )
        
        if not created:
            helpful_vote.is_helpful = False
            helpful_vote.save()
        
        return JsonResponse({'success': True, 'helpful': False})
    
    return JsonResponse({'success': False})


@login_required
def my_reviews(request):
    """Display user's reviews"""
    reviews = Review.objects.filter(customer=request.user).order_by('-created_at')
    
    context = {
        'reviews': reviews,
    }
    return render(request, 'reviews/my_reviews.html', context)


@login_required
def provider_my_reviews(request):
    """Display reviews received by provider"""
    if not hasattr(request.user, 'serviceprovider'):
        messages.warning(request, 'You need to register as a service provider first.')
        return redirect('users:become_provider')
    
    provider = request.user.serviceprovider
    reviews = Review.objects.filter(provider=provider, is_public=True).order_by('-created_at')
    
    context = {
        'provider': provider,
        'reviews': reviews,
    }
    return render(request, 'reviews/provider_my_reviews.html', context)


def update_provider_rating(provider):
    """Update provider's rating summary"""
    provider_rating, created = ProviderRating.objects.get_or_create(provider=provider)
    provider_rating.update_ratings()
    
    # Update provider's rating field
    provider.rating = provider_rating.average_rating
    provider.total_reviews = provider_rating.total_reviews
    provider.save()