from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from services.management.commands.populate_data import Command
from services.models import Service, ProviderService
from bookings.models import Booking


class BookingWorkflowTest(TestCase):
	def setUp(self):
		# Seed data using populate command
		Command().handle()
		self.client = Client()
		self.user = User.objects.get(username='john_doe')
		self.provider_user = User.objects.get(username='plumber_pro')
		self.client.login(username='john_doe', password='password123')
		# Ensure provider has at least one ProviderService
		provider = self.provider_user.serviceprovider
		if not provider.provider_services.exists():
			# create a ProviderService for testing
			service = Service.objects.filter(is_active=True).first()
			if service:
				ProviderService.objects.create(provider=provider, service=service, custom_price=service.base_price)

	def test_create_booking_and_payment_stub(self):
		provider_service = self.provider_user.serviceprovider.provider_services.first()
		# Create booking via view
		url = reverse('bookings:create_booking', args=(provider_service.id,))
		response = self.client.post(url, {
			'booking_date': '2025-10-20',
			'booking_time': '10:00',
			'service_address': 'Test address',
			'customer_phone': '9999999999',
			'duration_hours': '1'
		})
		self.assertEqual(response.status_code, 302)
		booking = Booking.objects.filter(customer=self.user).first()
		self.assertIsNotNone(booking)

		# Use payment stub
		pay_url = reverse('bookings:payment_stub', args=(booking.id,))
		resp = self.client.post(pay_url)
		self.assertEqual(resp.status_code, 302)
		booking.refresh_from_db()
		self.assertEqual(booking.payment_status, 'paid')
