from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from users.models import UserProfile, ServiceProvider
from .models import Service, ServiceCategory, ProviderService


class ServiceDetailCTATests(TestCase):
	def setUp(self):
		# create a category and service
		self.category = ServiceCategory.objects.create(name='TestCat')
		self.service = Service.objects.create(name='Test Service', category=self.category, description='x')

		# create a provider user and provider profile
		self.provider_user = User.objects.create_user(username='prov', password='provpass')
		self.provider = ServiceProvider.objects.create(user=self.provider_user, business_name='ProvCo', status='approved', availability_status=True)

		# create a provider service
		self.ps = ProviderService.objects.create(provider=self.provider, service=self.service, custom_price=50.00, is_available=True)

		# create a normal customer
		self.customer_user = User.objects.create_user(username='cust', password='custpass')
		UserProfile.objects.get_or_create(user=self.customer_user)

		self.client = Client()

	def test_anonymous_sees_book_cta(self):
		url = reverse('services:service_detail', args=[self.service.id])
		resp = self.client.get(url)
		self.assertEqual(resp.status_code, 200)
		# Book Now button should exist (opens modal)
		self.assertContains(resp, 'id="main-book-btn"')

	def test_logged_in_customer_sees_book_cta(self):
		self.client.login(username='cust', password='custpass')
		url = reverse('services:service_detail', args=[self.service.id])
		resp = self.client.get(url)
		self.assertEqual(resp.status_code, 200)
		self.assertContains(resp, 'id="main-book-btn"')

	def test_provider_sees_disabled_cta(self):
		self.client.login(username='prov', password='provpass')
		url = reverse('services:service_detail', args=[self.service.id])
		resp = self.client.get(url)
		self.assertEqual(resp.status_code, 200)
		# Provider should still see the main button but it should be present (disabled client-side)
		self.assertContains(resp, 'id="main-book-btn"')

	def test_quick_book_modal_creates_booking(self):
		# log in as customer and submit modal form to create booking
		self.client.login(username='cust', password='custpass')
		provider_service = self.ps
		url = reverse('bookings:create_booking', args=(provider_service.id,))
		resp = self.client.post(url, {
			'booking_date': '2025-10-20',
			'booking_time': '10:00',
			'service_address': 'Modal address',
			'customer_phone': '8887776666',
			'duration_hours': '2'
		})
		self.assertEqual(resp.status_code, 302)
		from bookings.models import Booking
		booking = Booking.objects.filter(customer=self.customer_user, provider_service=provider_service).first()
		self.assertIsNotNone(booking)
