from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    # Authentication
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('provider-login/', views.provider_login_view, name='provider_login'),
    path('logout/', views.logout_view, name='logout'),
    
    # User profiles
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    
    # Provider registration
    path('become-provider/', views.become_provider, name='become_provider'),
    path('provider-profile/', views.provider_profile, name='provider_profile'),
    path('provider-profile/edit/', views.edit_provider_profile, name='edit_provider_profile'),
    
    # Dashboards
    path('dashboard/', views.user_dashboard, name='dashboard'),
    path('provider-dashboard/', views.provider_dashboard, name='provider_dashboard'),
    path('provider/add-delivery-person/', views.add_delivery_person, name='add_delivery_person'),
    
    # Account management
    path('change-password/', views.change_password, name='change_password'),
    path('delete-account/', views.delete_account, name='delete_account'),
]

