from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
    # Booking management
    path('', views.booking_list, name='booking_list'),
    path('create/<int:provider_service_id>/', views.create_booking, name='create_booking'),
    path('<int:booking_id>/', views.booking_detail, name='booking_detail'),
    path('<int:booking_id>/edit/', views.edit_booking, name='edit_booking'),
    path('<int:booking_id>/cancel/', views.cancel_booking, name='cancel_booking'),
    
    # Provider booking management
    path('provider/', views.provider_booking_list, name='provider_booking_list'),
    path('<int:booking_id>/confirm/', views.confirm_booking, name='confirm_booking'),
    path('<int:booking_id>/start/', views.start_booking, name='start_booking'),
    path('<int:booking_id>/complete/', views.complete_booking, name='complete_booking'),
    
    # Reschedule requests
    path('<int:booking_id>/reschedule/', views.request_reschedule, name='request_reschedule'),
    path('<int:booking_id>/pay/', views.payment_stub, name='payment_stub'),
    path('reschedule/<int:reschedule_id>/approve/', views.approve_reschedule, name='approve_reschedule'),
    path('reschedule/<int:reschedule_id>/reject/', views.reject_reschedule, name='reject_reschedule'),
    
    # Booking history
    path('history/', views.booking_history, name='booking_history'),
    path('provider/history/', views.provider_booking_history, name='provider_booking_history'),
    
    # Calendar view
    path('calendar/', views.booking_calendar, name='booking_calendar'),
    path('provider/calendar/', views.provider_booking_calendar, name='provider_booking_calendar'),

    # Orders (simple single-item flow)
    path('order/create/<int:provider_service_id>/', views.create_order, name='create_order'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('order/<int:order_id>/assign-delivery/', views.assign_delivery, name='assign_delivery'),
]

