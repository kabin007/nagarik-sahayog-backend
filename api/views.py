from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import authenticate
from django.db.models import Q, Count
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, Report, Comment, Upvote, Alert, ServiceProvider, EmergencyTracking
from .serializers import (
    UserSerializer, ReportSerializer, ReportListSerializer, CommentSerializer,
    UpvoteSerializer, AlertSerializer, ServiceProviderSerializer,
    EmergencyTrackingSerializer, LoginSerializer, RegisterSerializer,
    ImageUploadSerializer
)


class RegisterView(APIView):
    """API view for user registration."""
    
    permission_classes = [AllowAny]
    
    def post(self, request):
        """Register a new user and return JWT tokens."""
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            
            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            
            user_data = UserSerializer(user).data
            return Response({
                'message': 'User registered successfully',
                'user': user_data,
                'tokens': {
                    'access': str(refresh.access_token),
                    'refresh': str(refresh)
                }
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """API view for user login."""
    
    permission_classes = [AllowAny]
    
    def post(self, request):
        """Authenticate user and return JWT tokens."""
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            phone = serializer.validated_data['phone']
            password = serializer.validated_data['password']
            
            user = authenticate(request, username=phone, password=password)
            
            if user is not None:
                # Generate JWT tokens
                refresh = RefreshToken.for_user(user)
                
                user_data = UserSerializer(user).data
                return Response({
                    'message': 'Login successful',
                    'user': user_data,
                    'tokens': {
                        'access': str(refresh.access_token),
                        'refresh': str(refresh)
                    }
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    'error': 'Invalid credentials'
                }, status=status.HTTP_401_UNAUTHORIZED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(APIView):
    """API view for user profile operations."""
    
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get authenticated user profile."""
        user = request.user
        serializer = UserSerializer(user)
        return Response({
            'user': serializer.data
        }, status=status.HTTP_200_OK)
    
    def put(self, request):
        """Update authenticated user profile."""
        user = request.user
        
        serializer = UserSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Profile updated successfully',
                'user': serializer.data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ReportListView(APIView):
    """API view for listing and creating reports."""
    
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get all reports with optional filtering."""
        reports = Report.objects.select_related('user').prefetch_related('comments')
        
        # Filter by type
        report_type = request.query_params.get('type', None)
        if report_type:
            reports = reports.filter(type=report_type)
        
        # Filter by status
        report_status = request.query_params.get('status', None)
        if report_status:
            reports = reports.filter(status=report_status)
        
        # Search
        search = request.query_params.get('search', None)
        if search:
            reports = reports.filter(
                Q(title__icontains=search) | 
                Q(description__icontains=search) |
                Q(location__icontains=search)
            )
        
        serializer = ReportListSerializer(reports, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def post(self, request):
        """Create a new report."""
        user = request.user
        
        serializer = ReportSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save(user=user)
            return Response({
                'message': 'Report created successfully',
                'report': serializer.data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ReportDetailView(APIView):
    """API view for retrieving, updating, and deleting a specific report."""
    
    permission_classes = [AllowAny]
    
    def get(self, request, report_id):
        """Get a specific report."""
        try:
            report = Report.objects.select_related('user').prefetch_related('comments__user').get(id=report_id)
        except Report.DoesNotExist:
            return Response({
                'error': 'Report not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = ReportSerializer(report, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def put(self, request, report_id):
        """Update a specific report."""
        try:
            report = Report.objects.get(id=report_id)
        except Report.DoesNotExist:
            return Response({
                'error': 'Report not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = ReportSerializer(report, data=request.data, partial=True, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Report updated successfully',
                'report': serializer.data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, report_id):
        """Delete a specific report."""
        try:
            report = Report.objects.get(id=report_id)
        except Report.DoesNotExist:
            return Response({
                'error': 'Report not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        report.delete()
        return Response({
            'message': 'Report deleted successfully'
        }, status=status.HTTP_204_NO_CONTENT)


class CommentListView(APIView):
    """API view for listing and creating comments."""
    
    permission_classes = [AllowAny]
    
    def get(self, request, report_id):
        """Get all comments for a specific report."""
        comments = Comment.objects.filter(report_id=report_id).select_related('user')
        serializer = CommentSerializer(comments, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def post(self, request, report_id):
        """Create a new comment on a report."""
        try:
            report = Report.objects.get(id=report_id)
        except Report.DoesNotExist:
            return Response({
                'error': 'Report not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # For now, use first user if no authentication
        user = User.objects.first()
        if not user:
            return Response({
                'error': 'No users found'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        data = request.data.copy()
        data['report'] = report_id
        data['user_id'] = user.id
        
        serializer = CommentSerializer(data=data)
        if serializer.is_valid():
            serializer.save(user=user, report=report)
            return Response({
                'message': 'Comment added successfully',
                'comment': serializer.data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpvoteView(APIView):
    """API view for upvoting/un-upvoting reports."""
    
    permission_classes = [AllowAny]
    
    def post(self, request, report_id):
        """Toggle upvote on a report."""
        try:
            report = Report.objects.get(id=report_id)
        except Report.DoesNotExist:
            return Response({
                'error': 'Report not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # For now, use first user if no authentication
        user = User.objects.first()
        if not user:
            return Response({
                'error': 'No users found'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user already upvoted
        upvote = Upvote.objects.filter(report=report, user=user).first()
        
        if upvote:
            # Remove upvote
            upvote.delete()
            report.upvotes = max(0, report.upvotes - 1)
            report.save()
            return Response({
                'message': 'Upvote removed',
                'upvoted': False,
                'upvotes': report.upvotes
            }, status=status.HTTP_200_OK)
        else:
            # Add upvote
            Upvote.objects.create(report=report, user=user)
            report.upvotes += 1
            report.save()
            return Response({
                'message': 'Upvote added',
                'upvoted': True,
                'upvotes': report.upvotes
            }, status=status.HTTP_201_CREATED)


class AlertListView(APIView):
    """API view for listing and creating alerts."""
    
    permission_classes = [AllowAny]
    
    def get(self, request):
        """Get all active alerts."""
        alerts = Alert.objects.filter(is_active=True)
        
        # Filter by level
        level = request.query_params.get('level', None)
        if level:
            alerts = alerts.filter(level=level)
        
        # Filter by type
        alert_type = request.query_params.get('type', None)
        if alert_type:
            alerts = alerts.filter(type=alert_type)
        
        serializer = AlertSerializer(alerts, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def post(self, request):
        """Create a new alert (admin only in production)."""
        serializer = AlertSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Alert created successfully',
                'alert': serializer.data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AlertDetailView(APIView):
    """API view for retrieving, updating, and deleting a specific alert."""
    
    permission_classes = [AllowAny]
    
    def get(self, request, alert_id):
        """Get a specific alert."""
        try:
            alert = Alert.objects.get(id=alert_id)
        except Alert.DoesNotExist:
            return Response({
                'error': 'Alert not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = AlertSerializer(alert)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def put(self, request, alert_id):
        """Update a specific alert."""
        try:
            alert = Alert.objects.get(id=alert_id)
        except Alert.DoesNotExist:
            return Response({
                'error': 'Alert not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = AlertSerializer(alert, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Alert updated successfully',
                'alert': serializer.data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, alert_id):
        """Delete a specific alert."""
        try:
            alert = Alert.objects.get(id=alert_id)
        except Alert.DoesNotExist:
            return Response({
                'error': 'Alert not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        alert.delete()
        return Response({
            'message': 'Alert deleted successfully'
        }, status=status.HTTP_204_NO_CONTENT)


class ServiceProviderListView(APIView):
    """API view for listing and creating service providers."""
    
    permission_classes = [AllowAny]
    
    def get(self, request):
        """Get all service providers with optional filtering."""
        providers = ServiceProvider.objects.filter(is_active=True)
        
        # Filter by service type
        service_type = request.query_params.get('service_type', None)
        if service_type:
            providers = providers.filter(service_type=service_type)
        
        # Search
        search = request.query_params.get('search', None)
        if search:
            providers = providers.filter(
                Q(name__icontains=search) | 
                Q(service_type__icontains=search)
            )
        
        serializer = ServiceProviderSerializer(providers, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def post(self, request):
        """Create a new service provider."""
        serializer = ServiceProviderSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Service provider created successfully',
                'provider': serializer.data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ServiceProviderDetailView(APIView):
    """API view for retrieving, updating, and deleting a specific service provider."""
    
    permission_classes = [AllowAny]
    
    def get(self, request, provider_id):
        """Get a specific service provider."""
        try:
            provider = ServiceProvider.objects.get(id=provider_id)
        except ServiceProvider.DoesNotExist:
            return Response({
                'error': 'Service provider not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = ServiceProviderSerializer(provider)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def put(self, request, provider_id):
        """Update a specific service provider."""
        try:
            provider = ServiceProvider.objects.get(id=provider_id)
        except ServiceProvider.DoesNotExist:
            return Response({
                'error': 'Service provider not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = ServiceProviderSerializer(provider, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Service provider updated successfully',
                'provider': serializer.data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, provider_id):
        """Delete a specific service provider."""
        try:
            provider = ServiceProvider.objects.get(id=provider_id)
        except ServiceProvider.DoesNotExist:
            return Response({
                'error': 'Service provider not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        provider.delete()
        return Response({
            'message': 'Service provider deleted successfully'
        }, status=status.HTTP_204_NO_CONTENT)


class EmergencyTrackingListView(APIView):
    """API view for listing and creating emergency tracking requests."""
    
    permission_classes = [AllowAny]
    
    def get(self, request):
        """Get all emergency tracking requests."""
        trackings = EmergencyTracking.objects.select_related('user')
        
        # Filter by status
        tracking_status = request.query_params.get('status', None)
        if tracking_status:
            trackings = trackings.filter(status=tracking_status)
        
        # Filter by user
        user_id = request.query_params.get('user_id', None)
        if user_id:
            trackings = trackings.filter(user_id=user_id)
        
        serializer = EmergencyTrackingSerializer(trackings, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def post(self, request):
        """Create a new emergency tracking request."""
        # For now, use first user if no authentication
        user = User.objects.first()
        if not user:
            return Response({
                'error': 'No users found'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        data = request.data.copy()
        data['user_id'] = user.id
        
        serializer = EmergencyTrackingSerializer(data=data)
        if serializer.is_valid():
            serializer.save(user=user)
            return Response({
                'message': 'Emergency request created successfully',
                'tracking': serializer.data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class EmergencyTrackingDetailView(APIView):
    """API view for retrieving, updating, and deleting a specific emergency tracking request."""
    
    permission_classes = [AllowAny]
    
    def get(self, request, tracking_id):
        """Get a specific emergency tracking request."""
        try:
            tracking = EmergencyTracking.objects.select_related('user').get(id=tracking_id)
        except EmergencyTracking.DoesNotExist:
            return Response({
                'error': 'Emergency tracking not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = EmergencyTrackingSerializer(tracking)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def put(self, request, tracking_id):
        """Update a specific emergency tracking request."""
        try:
            tracking = EmergencyTracking.objects.get(id=tracking_id)
        except EmergencyTracking.DoesNotExist:
            return Response({
                'error': 'Emergency tracking not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = EmergencyTrackingSerializer(tracking, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Emergency tracking updated successfully',
                'tracking': serializer.data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, tracking_id):
        """Delete a specific emergency tracking request."""
        try:
            tracking = EmergencyTracking.objects.get(id=tracking_id)
        except EmergencyTracking.DoesNotExist:
            return Response({
                'error': 'Emergency tracking not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        tracking.delete()
        return Response({
            'message': 'Emergency tracking deleted successfully'
        }, status=status.HTTP_204_NO_CONTENT)


class ImageUploadView(APIView):
    """API view for uploading images to Cloudinary."""
    
    permission_classes = [AllowAny]
    
    def post(self, request):
        """Upload an image to Cloudinary."""
        serializer = ImageUploadSerializer(data=request.data)
        if serializer.is_valid():
            result = serializer.save()
            return Response({
                'message': 'Image uploaded successfully',
                'data': result
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
