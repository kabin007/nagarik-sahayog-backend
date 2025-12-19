from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone
import cloudinary
import cloudinary.uploader


class UserManager(BaseUserManager):
    """Custom user manager for User model."""
    
    def create_user(self, phone, password=None, **extra_fields):
        """Create and save a regular user."""
        if not phone:
            raise ValueError('The Phone field must be set')
        user = self.model(phone=phone, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, phone, password=None, **extra_fields):
        """Create and save a superuser."""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        
        return self.create_user(phone, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Custom User model for Nagarik Sahyog."""
    
    ID_TYPE_CHOICES = [
        ('citizenship', 'Citizenship'),
        ('passport', 'Passport'),
        ('license', 'Driving License'),
    ]
    
    phone = models.CharField(max_length=15, unique=True)
    full_name = models.CharField(max_length=255)
    address = models.TextField()
    id_type = models.CharField(max_length=20, choices=ID_TYPE_CHOICES)
    id_number = models.CharField(max_length=50)
    profile_image = models.CharField(max_length=500, blank=True, null=True)  # Cloudinary URL
    
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)
    
    objects = UserManager()
    
    USERNAME_FIELD = 'phone'
    REQUIRED_FIELDS = ['full_name', 'address', 'id_type', 'id_number']
    
    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return f"{self.full_name} ({self.phone})"


class Report(models.Model):
    """Model for civic issue and emergency reports."""
    
    TYPE_CHOICES = [
        ('civic_issue', 'Civic Issue'),
        ('emergency', 'Emergency'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reports')
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    title = models.CharField(max_length=255)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    location = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    image = models.CharField(max_length=500, blank=True, null=True)  # Cloudinary URL
    upvotes = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'reports'
        ordering = ['-created_at']
        verbose_name = 'Report'
        verbose_name_plural = 'Reports'
    
    def __str__(self):
        return f"{self.title} - {self.user.full_name}"


class Comment(models.Model):
    """Model for comments on reports."""
    
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'comments'
        ordering = ['-created_at']
        verbose_name = 'Comment'
        verbose_name_plural = 'Comments'
    
    def __str__(self):
        return f"Comment by {self.user.full_name} on {self.report.title}"


class Upvote(models.Model):
    """Model for tracking upvotes on reports."""
    
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='user_upvotes')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='upvotes')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'upvotes'
        unique_together = ('report', 'user')
        verbose_name = 'Upvote'
        verbose_name_plural = 'Upvotes'
    
    def __str__(self):
        return f"{self.user.full_name} upvoted {self.report.title}"


class Alert(models.Model):
    """Model for disaster alerts."""
    
    TYPE_CHOICES = [
        ('flood', 'Flood'),
        ('landslide', 'Landslide'),
        ('earthquake', 'Earthquake'),
        ('fire', 'Fire'),
        ('other', 'Other'),
    ]
    
    LEVEL_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]
    
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    title = models.CharField(max_length=255)
    description = models.TextField()
    level = models.CharField(max_length=10, choices=LEVEL_CHOICES)
    location = models.CharField(max_length=255, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'alerts'
        ordering = ['-created_at']
        verbose_name = 'Alert'
        verbose_name_plural = 'Alerts'
    
    def __str__(self):
        return f"{self.title} - {self.level}"


class ServiceProvider(models.Model):
    """Model for service providers (utilities, emergency services, etc.)."""
    
    SERVICE_TYPE_CHOICES = [
        ('water', 'Water Service'),
        ('safety_tank', 'Safety Tank Clean'),
        ('mechanic', 'Mechanic'),
        ('blood', 'Blood Donation'),
        ('medicine', 'Medicine Service'),
        ('groceries', 'Groceries'),
        ('police', 'Police'),
        ('ambulance', 'Ambulance'),
        ('fire', 'Fire Department'),
    ]
    
    name = models.CharField(max_length=255)
    service_type = models.CharField(max_length=20, choices=SERVICE_TYPE_CHOICES)
    contact = models.CharField(max_length=15)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.0)
    distance = models.CharField(max_length=50, blank=True, null=True)  # e.g., "1.2 km"
    price_range = models.CharField(max_length=10, blank=True, null=True)  # e.g., "$", "$$", "$$$"
    image = models.CharField(max_length=500, blank=True, null=True)  # Cloudinary URL
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'service_providers'
        ordering = ['name']
        verbose_name = 'Service Provider'
        verbose_name_plural = 'Service Providers'
    
    def __str__(self):
        return f"{self.name} - {self.service_type}"


class EmergencyTracking(models.Model):
    """Model for tracking emergency service requests."""
    
    STATUS_CHOICES = [
        ('requested', 'Requested'),
        ('dispatched', 'Dispatched'),
        ('arrived', 'Arrived'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='emergency_requests')
    service_type = models.CharField(max_length=50)
    location = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='requested')
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'emergency_tracking'
        ordering = ['-created_at']
        verbose_name = 'Emergency Tracking'
        verbose_name_plural = 'Emergency Trackings'
    
    def __str__(self):
        return f"{self.service_type} - {self.user.full_name} - {self.status}"
