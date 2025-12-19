from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView
from .views import (
    RegisterView, LoginView, UserProfileView,
    ReportListView, ReportDetailView,
    CommentListView, UpvoteView,
    AlertListView, AlertDetailView,
    ServiceProviderListView, ServiceProviderDetailView,
    EmergencyTrackingListView, EmergencyTrackingDetailView,
    ImageUploadView
)

app_name = 'api'

urlpatterns = [
    # Authentication endpoints
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('auth/token/verify/', TokenVerifyView.as_view(), name='token-verify'),
    
    # User profile endpoints
    path('users/profile/', UserProfileView.as_view(), name='user-profile'),
    
    # Report endpoints
    path('reports/', ReportListView.as_view(), name='report-list'),
    path('reports/<int:report_id>/', ReportDetailView.as_view(), name='report-detail'),
    
    # Comment endpoints
    path('reports/<int:report_id>/comments/', CommentListView.as_view(), name='comment-list'),
    
    # Upvote endpoints
    path('reports/<int:report_id>/upvote/', UpvoteView.as_view(), name='upvote'),
    
    # Alert endpoints
    path('alerts/', AlertListView.as_view(), name='alert-list'),
    path('alerts/<int:alert_id>/', AlertDetailView.as_view(), name='alert-detail'),
    
    # Service provider endpoints
    path('service-providers/', ServiceProviderListView.as_view(), name='service-provider-list'),
    path('service-providers/<int:provider_id>/', ServiceProviderDetailView.as_view(), name='service-provider-detail'),
    
    # Emergency tracking endpoints
    path('emergency-tracking/', EmergencyTrackingListView.as_view(), name='emergency-tracking-list'),
    path('emergency-tracking/<int:tracking_id>/', EmergencyTrackingDetailView.as_view(), name='emergency-tracking-detail'),
    
    # Image upload endpoint
    path('upload/image/', ImageUploadView.as_view(), name='image-upload'),
]
