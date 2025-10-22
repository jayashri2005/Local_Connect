from django.test import TestCase, Client
from django.contrib.auth.models import User
from services.management.commands.populate_data import Command
from bookings.models import Booking
from reviews.models import Review
from django.urls import reverse


class ReviewTest(TestCase):
	def setUp(self):
		Command().handle()
		self.client = Client()
		self.user = User.objects.get(username='john_doe')
		self.provider_user = User.objects.get(username='plumber_pro')
		self.client.login(username='john_doe', password='password123')
		# Ensure provider has a ProviderService
		provider = self.provider_user.serviceprovider
		if not provider.provider_services.exists():
			from services.models import Service, ProviderService
			service = Service.objects.filter(is_active=True).first()
			if service:
				ProviderService.objects.create(provider=provider, service=service, custom_price=service.base_price)

	def test_create_review_for_completed_booking(self):
		# Create a booking and mark it completed
		provider_service = self.provider_user.serviceprovider.provider_services.first()
		booking = Booking.objects.create(
			customer=self.user,
			provider=self.provider_user.serviceprovider,
			provider_service=provider_service,
			service_name=provider_service.service.name,
			service_price=provider_service.final_price,
			total_amount=provider_service.final_price,
			booking_date='2025-10-10',
			booking_time='10:00',
			status='completed'
		)

		url = reverse('reviews:create_review', args=(booking.id,))
		response = self.client.post(url, {
			'rating': '5',
			'title': 'Great service',
			'comment': 'Did a wonderful job'
		})
		self.assertEqual(response.status_code, 302)
		review = Review.objects.filter(booking=booking).first()
		self.assertIsNotNone(review)
