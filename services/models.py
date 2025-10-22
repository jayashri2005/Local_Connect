from django.db import models
from django.contrib.auth.models import User
from users.models import ServiceProvider


class ServiceCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True)  # Font Awesome icon class
    image = models.ImageField(upload_to='category_images/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Service Categories"

    def __str__(self):
        return self.name


class Service(models.Model):
    name = models.CharField(max_length=200, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    category = models.ForeignKey(ServiceCategory, on_delete=models.CASCADE, related_name='services', blank=True, null=True)
    base_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    price_unit = models.CharField(max_length=50, default='per hour', blank=True, null=True)
    duration_hours = models.PositiveIntegerField(default=1, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.category.name}"


class ProviderService(models.Model):
    provider = models.ForeignKey(ServiceProvider, on_delete=models.CASCADE, related_name='provider_services')
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='provider_services')
    custom_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    custom_description = models.TextField(blank=True)
    is_available = models.BooleanField(default=True)
    min_duration = models.PositiveIntegerField(default=1)  # minimum hours required
    max_duration = models.PositiveIntegerField(default=8)  # maximum hours in a day
    advance_booking_days = models.PositiveIntegerField(default=7)  # how many days in advance can be booked
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('provider', 'service')

    def __str__(self):
        return f"{self.provider.business_name} - {self.service.name}"

    @property
    def final_price(self):
        return self.custom_price if self.custom_price else self.service.base_price


class ServiceImage(models.Model):
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='service_images/')
    caption = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.service.name} - Image"


class ProviderServiceImage(models.Model):
    provider_service = models.ForeignKey(ProviderService, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='provider_service_images/')
    caption = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.provider_service.provider.business_name} - {self.provider_service.service.name} - Image"