from django.contrib import admin
from .models import Booking, BookingStatusHistory, RescheduleRequest
from .models import Order, OrderItem


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
	list_display = ('id', 'booking_id', 'service_name', 'customer', 'provider', 'status', 'payment_status', 'booking_date')
	list_filter = ('status', 'payment_status', 'booking_date')
	search_fields = ('booking_id', 'service_name', 'customer__username', 'provider__business_name')


@admin.register(BookingStatusHistory)
class BookingStatusHistoryAdmin(admin.ModelAdmin):
	list_display = ('id', 'booking', 'status', 'changed_at', 'changed_by')
	search_fields = ('booking__booking_id', 'status')


@admin.register(RescheduleRequest)
class RescheduleRequestAdmin(admin.ModelAdmin):
	list_display = ('id', 'booking', 'requested_by', 'requested_date', 'requested_time', 'status')
	list_filter = ('status',)
	search_fields = ('booking__booking_id', 'requested_by__username')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
	list_display = ('id', 'order_id', 'customer', 'provider', 'status', 'payment_status', 'created_at')
	list_filter = ('status', 'payment_status', 'created_at')
	search_fields = ('order_id', 'customer__username', 'provider__business_name')


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
	list_display = ('id', 'order', 'name', 'quantity', 'unit_price', 'total_price')
	search_fields = ('order__order_id', 'name')
