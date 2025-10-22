from django.urls import path
from . import views

app_name = 'reviews'

urlpatterns = [
    # Reviews
    path('', views.review_list, name='review_list'),
    path('create/<int:booking_id>/', views.create_review, name='create_review'),
    path('<int:review_id>/', views.review_detail, name='review_detail'),
    path('<int:review_id>/edit/', views.edit_review, name='edit_review'),
    path('<int:review_id>/delete/', views.delete_review, name='delete_review'),
    
    # Provider reviews
    path('provider/<int:provider_id>/', views.provider_reviews, name='provider_reviews'),
    path('provider/<int:provider_id>/<int:service_id>/', views.provider_service_reviews, name='provider_service_reviews'),
    
    # Review responses
    path('<int:review_id>/respond/', views.respond_to_review, name='respond_to_review'),
    path('response/<int:response_id>/edit/', views.edit_review_response, name='edit_review_response'),
    path('response/<int:response_id>/delete/', views.delete_review_response, name='delete_review_response'),
    
    # Review interactions
    path('<int:review_id>/helpful/', views.mark_review_helpful, name='mark_review_helpful'),
    path('<int:review_id>/not-helpful/', views.mark_review_not_helpful, name='mark_review_not_helpful'),
    
    # My reviews
    path('my-reviews/', views.my_reviews, name='my_reviews'),
    path('provider/my-reviews/', views.provider_my_reviews, name='provider_my_reviews'),
]

