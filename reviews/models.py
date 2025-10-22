from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from bookings.models import Booking
from services.models import ProviderService
from users.models import ServiceProvider


class Review(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='review')
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews_given')
    provider = models.ForeignKey(ServiceProvider, on_delete=models.CASCADE, related_name='reviews_received')
    provider_service = models.ForeignKey(ProviderService, on_delete=models.CASCADE, related_name='reviews', blank=True, null=True)
    
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Rating from 1 to 5 stars"
    )
    title = models.CharField(max_length=200, blank=True, null=True)
    comment = models.TextField(blank=True, null=True)
    
    # Specific ratings
    quality_rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        default=5
    )
    timeliness_rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        default=5
    )
    communication_rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        default=5
    )
    value_rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        default=5
    )
    
    is_verified = models.BooleanField(default=True)  # Verified booking
    is_anonymous = models.BooleanField(default=False)
    is_public = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.customer.username} - {self.provider.business_name} - {self.rating} stars"

    @property
    def overall_rating(self):
        return (
            self.quality_rating + 
            self.timeliness_rating + 
            self.communication_rating + 
            self.value_rating
        ) / 4


class ReviewImage(models.Model):
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='review_images/')
    caption = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.review.customer.username} - Review Image"


class ReviewResponse(models.Model):
    review = models.OneToOneField(Review, on_delete=models.CASCADE, related_name='response')
    provider = models.ForeignKey(ServiceProvider, on_delete=models.CASCADE, related_name='review_responses')
    response_text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Response to {self.review.customer.username}'s review"


class ReviewHelpful(models.Model):
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='helpful_votes')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    is_helpful = models.BooleanField()  # True for helpful, False for not helpful
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('review', 'user')

    def __str__(self):
        return f"{self.user.username} - {'Helpful' if self.is_helpful else 'Not Helpful'}"


class ProviderRating(models.Model):
    provider = models.OneToOneField(ServiceProvider, on_delete=models.CASCADE, related_name='rating_summary')
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    total_reviews = models.PositiveIntegerField(default=0)
    
    # Rating breakdown
    five_star_count = models.PositiveIntegerField(default=0)
    four_star_count = models.PositiveIntegerField(default=0)
    three_star_count = models.PositiveIntegerField(default=0)
    two_star_count = models.PositiveIntegerField(default=0)
    one_star_count = models.PositiveIntegerField(default=0)
    
    # Category ratings
    avg_quality_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    avg_timeliness_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    avg_communication_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    avg_value_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.provider.business_name} - {self.average_rating} stars ({self.total_reviews} reviews)"

    def update_ratings(self):
        """Update rating summary based on all reviews"""
        reviews = Review.objects.filter(provider=self.provider, is_public=True)
        
        if reviews.exists():
            self.total_reviews = reviews.count()
            self.average_rating = sum(review.rating for review in reviews) / self.total_reviews
            
            # Update star counts
            self.five_star_count = reviews.filter(rating=5).count()
            self.four_star_count = reviews.filter(rating=4).count()
            self.three_star_count = reviews.filter(rating=3).count()
            self.two_star_count = reviews.filter(rating=2).count()
            self.one_star_count = reviews.filter(rating=1).count()
            
            # Update category averages
            self.avg_quality_rating = sum(review.quality_rating for review in reviews) / self.total_reviews
            self.avg_timeliness_rating = sum(review.timeliness_rating for review in reviews) / self.total_reviews
            self.avg_communication_rating = sum(review.communication_rating for review in reviews) / self.total_reviews
            self.avg_value_rating = sum(review.value_rating for review in reviews) / self.total_reviews
        else:
            self.total_reviews = 0
            self.average_rating = 0.00
            self.five_star_count = 0
            self.four_star_count = 0
            self.three_star_count = 0
            self.two_star_count = 0
            self.one_star_count = 0
            self.avg_quality_rating = 0.00
            self.avg_timeliness_rating = 0.00
            self.avg_communication_rating = 0.00
            self.avg_value_rating = 0.00
        
        self.save()