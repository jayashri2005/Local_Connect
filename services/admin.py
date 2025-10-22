from django.contrib import admin
from .models import Service, ServiceCategory, ProviderService, ServiceImage, ProviderServiceImage


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
	list_display = ('id', 'name', 'is_active', 'created_at')
	search_fields = ('name',)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
	list_display = ('id', 'name', 'category', 'base_price', 'is_active', 'created_at')
	list_filter = ('is_active', 'category')
	search_fields = ('name', 'description')


@admin.register(ProviderService)
class ProviderServiceAdmin(admin.ModelAdmin):
	list_display = ('id', 'provider', 'service', 'final_price', 'is_available', 'created_at')
	list_filter = ('is_available',)
	search_fields = ('provider__business_name', 'service__name')
	actions = ['set_available']

	def set_available(self, request, queryset):
		queryset.update(is_available=True)
	set_available.short_description = "Set selected provider services as available"


@admin.register(ServiceImage)
class ServiceImageAdmin(admin.ModelAdmin):
	list_display = ('id', 'service', 'image', 'is_primary', 'created_at')
	search_fields = ('service__name',)


@admin.register(ProviderServiceImage)
class ProviderServiceImageAdmin(admin.ModelAdmin):
	list_display = ('id', 'provider_service', 'image', 'is_primary', 'created_at')
	search_fields = ('provider_service__service__name',)
