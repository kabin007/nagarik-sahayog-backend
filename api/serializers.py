from rest_framework import serializers
from .models import User, Report, Comment, Upvote, Alert, ServiceProvider, EmergencyTracking
import cloudinary.uploader


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model."""
    
    password = serializers.CharField(write_only=True, required=False)
    
    class Meta:
        model = User
        fields = [
            'id', 'phone', 'full_name', 'address', 'id_type', 
            'id_number', 'profile_image', 'date_joined', 'password'
        ]
        read_only_fields = ['id', 'date_joined']
    
    def create(self, validated_data):
        """Create a new user with encrypted password."""
        password = validated_data.pop('password', None)
        user = User.objects.create(**validated_data)
        if password:
            user.set_password(password)
            user.save()
        return user
    
    def update(self, instance, validated_data):
        """Update user instance."""
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for user profile with minimal information."""
    
    class Meta:
        model = User
        fields = ['id', 'full_name', 'profile_image']


class CommentSerializer(serializers.ModelSerializer):
    """Serializer for Comment model."""
    
    user = UserProfileSerializer(read_only=True)
    user_id = serializers.IntegerField(write_only=True, required=False)
    
    class Meta:
        model = Comment
        fields = ['id', 'report', 'user', 'user_id', 'content', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class UpvoteSerializer(serializers.ModelSerializer):
    """Serializer for Upvote model."""
    
    class Meta:
        model = Upvote
        fields = ['id', 'report', 'user', 'created_at']
        read_only_fields = ['id', 'created_at']


class ReportSerializer(serializers.ModelSerializer):
    """Serializer for Report model."""
    
    user = UserProfileSerializer(read_only=True)
    user_id = serializers.IntegerField(write_only=True, required=False)
    comments = CommentSerializer(many=True, read_only=True)
    comments_count = serializers.SerializerMethodField()
    user_has_upvoted = serializers.SerializerMethodField()
    
    class Meta:
        model = Report
        fields = [
            'id', 'user', 'user_id', 'type', 'title', 'description', 
            'status', 'location', 'latitude', 'longitude', 'image', 
            'upvotes', 'comments', 'comments_count', 'user_has_upvoted',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'upvotes', 'created_at', 'updated_at']
    
    def get_comments_count(self, obj):
        """Get the count of comments for this report."""
        return obj.comments.count()
    
    def get_user_has_upvoted(self, obj):
        """Check if the current user has upvoted this report."""
        request = self.context.get('request')
        if request and hasattr(request, 'user') and request.user.is_authenticated:
            return Upvote.objects.filter(report=obj, user=request.user).exists()
        return False


class ReportListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing reports."""
    
    user = UserProfileSerializer(read_only=True)
    comments_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Report
        fields = [
            'id', 'user', 'type', 'title', 'description', 'status', 
            'location', 'image', 'upvotes', 'comments_count', 'created_at'
        ]
    
    def get_comments_count(self, obj):
        """Get the count of comments for this report."""
        return obj.comments.count()


class AlertSerializer(serializers.ModelSerializer):
    """Serializer for Alert model."""
    
    class Meta:
        model = Alert
        fields = [
            'id', 'type', 'title', 'description', 'level', 
            'location', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ServiceProviderSerializer(serializers.ModelSerializer):
    """Serializer for ServiceProvider model."""
    
    class Meta:
        model = ServiceProvider
        fields = [
            'id', 'name', 'service_type', 'contact', 'rating', 
            'distance', 'price_range', 'image', 'latitude', 
            'longitude', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class EmergencyTrackingSerializer(serializers.ModelSerializer):
    """Serializer for EmergencyTracking model."""
    
    user = UserProfileSerializer(read_only=True)
    user_id = serializers.IntegerField(write_only=True, required=False)
    
    class Meta:
        model = EmergencyTracking
        fields = [
            'id', 'user', 'user_id', 'service_type', 'location', 
            'latitude', 'longitude', 'status', 'notes', 
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class LoginSerializer(serializers.Serializer):
    """Serializer for user login."""
    
    phone = serializers.CharField(max_length=15)
    password = serializers.CharField(write_only=True)


class RegisterSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""
    
    password = serializers.CharField(write_only=True, min_length=6)
    
    class Meta:
        model = User
        fields = ['phone', 'full_name', 'address', 'id_type', 'id_number', 'password']
    
    def create(self, validated_data):
        """Create a new user."""
        password = validated_data.pop('password')
        user = User.objects.create(**validated_data)
        user.set_password(password)
        user.save()
        return user


class ImageUploadSerializer(serializers.Serializer):
    """Serializer for image upload to Cloudinary."""
    
    image = serializers.ImageField()
    folder = serializers.CharField(max_length=100, required=False, default='nagarik-sahyog')
    
    def save(self):
        """Upload image to Cloudinary and return the URL."""
        image = self.validated_data['image']
        folder = self.validated_data.get('folder', 'nagarik-sahyog')
        
        # Upload to Cloudinary
        upload_result = cloudinary.uploader.upload(
            image,
            folder=folder,
            resource_type='auto'
        )
        
        return {
            'url': upload_result['secure_url'],
            'public_id': upload_result['public_id'],
            'format': upload_result['format'],
            'width': upload_result.get('width'),
            'height': upload_result.get('height'),
        }
