from django.urls import path
from . import views

app_name = 'services'

urlpatterns = [
    # Service browsing
    path('', views.service_list, name='service_list'),
    path('category/<int:category_id>/', views.service_list_by_category, name='service_list_by_category'),
    path('search/', views.service_search, name='service_search'),
    path('<int:service_id>/', views.service_detail, name='service_detail'),
    
    # Provider services
    path('provider/<int:provider_id>/', views.provider_services, name='provider_services'),
    path('provider/<int:provider_id>/<int:service_id>/', views.provider_service_detail, name='provider_service_detail'),
    
    # Provider management
    path('my-services/', views.my_services, name='my_services'),
    path('add-service/', views.add_provider_service, name='add_provider_service'),
    path('edit-service/<int:provider_service_id>/', views.edit_provider_service, name='edit_provider_service'),
    path('delete-service/<int:provider_service_id>/', views.delete_provider_service, name='delete_provider_service'),
    
    # Service management (admin/provider)
    path('manage/', views.manage_services, name='manage_services'),
    path('create/', views.create_service, name='create_service'),
    path('edit/<int:service_id>/', views.edit_service, name='edit_service'),
    path('delete/<int:service_id>/', views.delete_service, name='delete_service'),
    
    # Categories
    path('categories/', views.category_list, name='category_list'),
]

