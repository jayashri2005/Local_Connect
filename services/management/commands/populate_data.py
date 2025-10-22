from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from services.models import ServiceCategory, Service
from users.models import UserProfile, ServiceProvider


class Command(BaseCommand):
    help = 'Populate the database with initial data'

    def handle(self, *args, **options):
        self.stdout.write('Creating service categories...')
        
        # Create service categories
        categories_data = [
            {
                'name': 'Plumbing',
                'description': 'Professional plumbing services including repairs, installations, and maintenance',
                'icon': 'fas fa-wrench',
                'is_active': True
            },
            {
                'name': 'Electrical',
                'description': 'Certified electrical services for all your electrical needs',
                'icon': 'fas fa-bolt',
                'is_active': True
            },
            {
                'name': 'Cleaning',
                'description': 'Professional cleaning services for homes and offices',
                'icon': 'fas fa-broom',
                'is_active': True
            },
            {
                'name': 'Painting',
                'description': 'Interior and exterior painting services',
                'icon': 'fas fa-paint-brush',
                'is_active': True
            },
            {
                'name': 'Carpentry',
                'description': 'Custom carpentry and furniture services',
                'icon': 'fas fa-hammer',
                'is_active': True
            },
            {
                'name': 'Tutoring',
                'description': 'Academic support and skill development',
                'icon': 'fas fa-graduation-cap',
                'is_active': True
            },
            {
                'name': 'Cooking',
                'description': 'Personal chef services and cooking classes',
                'icon': 'fas fa-utensils',
                'is_active': True
            },
            {
                'name': 'Gardening',
                'description': 'Landscaping and garden maintenance services',
                'icon': 'fas fa-leaf',
                'is_active': True
            }
        ]

        categories = {}
        for cat_data in categories_data:
            category, created = ServiceCategory.objects.get_or_create(
                name=cat_data['name'],
                defaults=cat_data
            )
            categories[cat_data['name']] = category
            if created:
                self.stdout.write(f'Created category: {category.name}')

        self.stdout.write('Creating services...')
        
        # Create services
        services_data = [
            {
                'name': 'Emergency Plumbing Repair',
                'description': '24/7 emergency plumbing services for urgent repairs including leaks, clogs, and pipe bursts.',
                'category': categories['Plumbing'],
                'base_price': 500.00,
                'price_unit': 'per hour',
                'duration_hours': 1
            },
            {
                'name': 'Bathroom Renovation',
                'description': 'Complete bathroom renovation including plumbing, tiling, and fixtures.',
                'category': categories['Plumbing'],
                'base_price': 1500.00,
                'price_unit': 'per day',
                'duration_hours': 8
            },
            {
                'name': 'Electrical Wiring',
                'description': 'Professional electrical wiring for new constructions and renovations.',
                'category': categories['Electrical'],
                'base_price': 800.00,
                'price_unit': 'per hour',
                'duration_hours': 2
            },
            {
                'name': 'Circuit Breaker Repair',
                'description': 'Circuit breaker installation, repair, and replacement services.',
                'category': categories['Electrical'],
                'base_price': 600.00,
                'price_unit': 'per hour',
                'duration_hours': 1
            },
            {
                'name': 'Deep House Cleaning',
                'description': 'Comprehensive house cleaning including all rooms, appliances, and fixtures.',
                'category': categories['Cleaning'],
                'base_price': 800.00,
                'price_unit': 'per visit',
                'duration_hours': 4
            },
            {
                'name': 'Regular House Cleaning',
                'description': 'Weekly or bi-weekly house cleaning service.',
                'category': categories['Cleaning'],
                'base_price': 400.00,
                'price_unit': 'per visit',
                'duration_hours': 2
            },
            {
                'name': 'Interior Painting',
                'description': 'Professional interior painting for rooms, apartments, and houses.',
                'category': categories['Painting'],
                'base_price': 1200.00,
                'price_unit': 'per room',
                'duration_hours': 6
            },
            {
                'name': 'Exterior Painting',
                'description': 'Exterior house painting with weather-resistant paints.',
                'category': categories['Painting'],
                'base_price': 2000.00,
                'price_unit': 'per day',
                'duration_hours': 8
            },
            {
                'name': 'Custom Furniture',
                'description': 'Custom-made furniture according to your specifications.',
                'category': categories['Carpentry'],
                'base_price': 1000.00,
                'price_unit': 'per piece',
                'duration_hours': 4
            },
            {
                'name': 'Furniture Repair',
                'description': 'Professional furniture repair and restoration services.',
                'category': categories['Carpentry'],
                'base_price': 300.00,
                'price_unit': 'per hour',
                'duration_hours': 2
            },
            {
                'name': 'Math Tutoring',
                'description': 'One-on-one math tutoring for students of all levels.',
                'category': categories['Tutoring'],
                'base_price': 500.00,
                'price_unit': 'per hour',
                'duration_hours': 1
            },
            {
                'name': 'Science Tutoring',
                'description': 'Physics, Chemistry, and Biology tutoring sessions.',
                'category': categories['Tutoring'],
                'base_price': 600.00,
                'price_unit': 'per hour',
                'duration_hours': 1
            },
            {
                'name': 'Personal Chef Service',
                'description': 'Personal chef for meal preparation and cooking.',
                'category': categories['Cooking'],
                'base_price': 1500.00,
                'price_unit': 'per meal',
                'duration_hours': 3
            },
            {
                'name': 'Cooking Classes',
                'description': 'Learn to cook with professional chef guidance.',
                'category': categories['Cooking'],
                'base_price': 800.00,
                'price_unit': 'per session',
                'duration_hours': 2
            },
            {
                'name': 'Garden Landscaping',
                'description': 'Complete garden design and landscaping services.',
                'category': categories['Gardening'],
                'base_price': 2000.00,
                'price_unit': 'per project',
                'duration_hours': 8
            },
            {
                'name': 'Garden Maintenance',
                'description': 'Regular garden maintenance including pruning, weeding, and care.',
                'category': categories['Gardening'],
                'base_price': 400.00,
                'price_unit': 'per visit',
                'duration_hours': 2
            }
        ]

        for service_data in services_data:
            service, created = Service.objects.get_or_create(
                name=service_data['name'],
                defaults=service_data
            )
            if created:
                self.stdout.write(f'Created service: {service.name}')

        self.stdout.write('Creating sample users...')
        
        # Create sample users
        sample_users = [
            {
                'username': 'john_doe',
                'email': 'john@example.com',
                'first_name': 'John',
                'last_name': 'Doe',
                'password': 'password123'
            },
            {
                'username': 'jane_smith',
                'email': 'jane@example.com',
                'first_name': 'Jane',
                'last_name': 'Smith',
                'password': 'password123'
            },
            {
                'username': 'mike_wilson',
                'email': 'mike@example.com',
                'first_name': 'Mike',
                'last_name': 'Wilson',
                'password': 'password123'
            }
        ]

        for user_data in sample_users:
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults={
                    'email': user_data['email'],
                    'first_name': user_data['first_name'],
                    'last_name': user_data['last_name']
                }
            )
            if created:
                user.set_password(user_data['password'])
                user.save()
                # Create or get user profile (idempotent)
                profile, prof_created = UserProfile.objects.get_or_create(
                    user=user,
                    defaults={
                        'phone_number': '+91-9876543210',
                        'city': 'Mumbai',
                        'state': 'Maharashtra',
                        'pincode': '400001'
                    }
                )
                if prof_created:
                    self.stdout.write(f'Created user: {user.username}')

        self.stdout.write('Creating sample service providers...')
        
        # Create sample service providers
        providers_data = [
            {
                'username': 'plumber_pro',
                'email': 'plumber@example.com',
                'first_name': 'Raj',
                'last_name': 'Kumar',
                'business_name': 'Raj Plumbing Services',
                'business_description': 'Professional plumbing services with 10+ years of experience',
                'business_address': '123 Main Street, Mumbai, Maharashtra',
                'business_phone': '+91-9876543211',
                'business_email': 'raj@plumbing.com',
                'years_of_experience': 10,
                'status': 'approved'
            },
            {
                'username': 'cleaner_pro',
                'email': 'cleaner@example.com',
                'first_name': 'Priya',
                'last_name': 'Sharma',
                'business_name': 'Sparkle Cleaning Services',
                'business_description': 'Professional cleaning services for homes and offices',
                'business_address': '456 Park Avenue, Mumbai, Maharashtra',
                'business_phone': '+91-9876543212',
                'business_email': 'priya@cleaning.com',
                'years_of_experience': 5,
                'status': 'approved'
            },
            {
                'username': 'electrician_pro',
                'email': 'electrician@example.com',
                'first_name': 'Amit',
                'last_name': 'Patel',
                'business_name': 'Amit Electrical Works',
                'business_description': 'Certified electrical services for all your electrical needs',
                'business_address': '789 Electric Lane, Mumbai, Maharashtra',
                'business_phone': '+91-9876543213',
                'business_email': 'amit@electrical.com',
                'years_of_experience': 8,
                'status': 'approved'
            }
        ]

        for provider_data in providers_data:
            user, created = User.objects.get_or_create(
                username=provider_data['username'],
                defaults={
                    'email': provider_data['email'],
                    'first_name': provider_data['first_name'],
                    'last_name': provider_data['last_name']
                }
            )
            if created:
                user.set_password('password123')
                user.save()

            # Create or get user profile for provider
            profile, prof_created = UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'phone_number': provider_data['business_phone'],
                    'city': 'Mumbai',
                    'state': 'Maharashtra',
                    'pincode': '400001'
                }
            )

            # Create or get service provider (idempotent)
            sp, sp_created = ServiceProvider.objects.get_or_create(
                user=user,
                defaults={
                    'business_name': provider_data['business_name'],
                    'business_description': provider_data['business_description'],
                    'business_address': provider_data['business_address'],
                    'business_phone': provider_data['business_phone'],
                    'business_email': provider_data['business_email'],
                    'years_of_experience': provider_data['years_of_experience'],
                    'status': provider_data['status']
                }
            )
            if sp_created:
                self.stdout.write(f'Created provider: {provider_data["business_name"]}')

        self.stdout.write(
            self.style.SUCCESS('Successfully populated database with initial data!')
        )
        self.stdout.write('Sample login credentials:')
        self.stdout.write('Admin: admin / admin123')
        self.stdout.write('User: john_doe / password123')
        self.stdout.write('Provider: plumber_pro / password123')









