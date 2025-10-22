from django.contrib import admin
from .models import Review, ReviewImage, ReviewResponse, ReviewHelpful, ProviderRating


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
	list_display = ('id', 'booking', 'customer', 'provider', 'rating', 'created_at', 'is_public')
	list_filter = ('rating', 'is_public')
	search_fields = ('booking__booking_id', 'customer__username', 'provider__business_name')


@admin.register(ReviewImage)
class ReviewImageAdmin(admin.ModelAdmin):
	list_display = ('id', 'review', 'image', 'created_at')


@admin.register(ReviewResponse)
class ReviewResponseAdmin(admin.ModelAdmin):
	list_display = ('id', 'review', 'provider', 'created_at')


@admin.register(ReviewHelpful)
class ReviewHelpfulAdmin(admin.ModelAdmin):
	list_display = ('id', 'review', 'user', 'is_helpful', 'created_at')


@admin.register(ProviderRating)
class ProviderRatingAdmin(admin.ModelAdmin):
	list_display = ('id', 'provider', 'average_rating', 'total_reviews')
