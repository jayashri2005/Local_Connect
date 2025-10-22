from django.contrib import admin
from .models import UserProfile, ServiceProvider, DeliveryPerson


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
	list_display = ('id', 'user', 'phone_number', 'is_verified', 'date_joined')
	search_fields = ('user__username', 'phone_number')


@admin.register(ServiceProvider)
class ServiceProviderAdmin(admin.ModelAdmin):
	list_display = ('id', 'business_name', 'user', 'status', 'rating', 'availability_status')
	list_filter = ('status', 'availability_status')
	search_fields = ('business_name', 'user__username')
	actions = ['approve_selected', 'set_available']

	def approve_selected(self, request, queryset):
		queryset.update(status='approved')
	def set_available(self, request, queryset):
		queryset.update(availability_status=True)


@admin.register(DeliveryPerson)
class DeliveryPersonAdmin(admin.ModelAdmin):
	list_display = ('id', 'user', 'provider', 'phone_number', 'is_active')
	list_filter = ('is_active',)
	search_fields = ('user__username', 'provider__business_name')
