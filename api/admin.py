from django.contrib import admin
from .models import User, Report, Comment, Upvote, Alert, ServiceProvider, EmergencyTracking


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    """Admin configuration for User model."""
    
    list_display = ['phone', 'full_name', 'id_type', 'is_active', 'date_joined']
    list_filter = ['is_active', 'id_type', 'date_joined']
    search_fields = ['phone', 'full_name', 'address']
    ordering = ['-date_joined']
    readonly_fields = ['date_joined']


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    """Admin configuration for Report model."""
    
    list_display = ['title', 'user', 'type', 'status', 'location', 'upvotes', 'created_at']
    list_filter = ['type', 'status', 'created_at']
    search_fields = ['title', 'description', 'location', 'user__full_name']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at', 'upvotes']


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Admin configuration for Comment model."""
    
    list_display = ['report', 'user', 'content_preview', 'created_at']
    list_filter = ['created_at']
    search_fields = ['content', 'user__full_name', 'report__title']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']
    
    def content_preview(self, obj):
        """Show preview of comment content."""
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'


@admin.register(Upvote)
class UpvoteAdmin(admin.ModelAdmin):
    """Admin configuration for Upvote model."""
    
    list_display = ['report', 'user', 'created_at']
    list_filter = ['created_at']
    search_fields = ['report__title', 'user__full_name']
    ordering = ['-created_at']
    readonly_fields = ['created_at']


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    """Admin configuration for Alert model."""
    
    list_display = ['title', 'type', 'level', 'location', 'is_active', 'created_at']
    list_filter = ['type', 'level', 'is_active', 'created_at']
    search_fields = ['title', 'description', 'location']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(ServiceProvider)
class ServiceProviderAdmin(admin.ModelAdmin):
    """Admin configuration for ServiceProvider model."""
    
    list_display = ['name', 'service_type', 'contact', 'rating', 'distance', 'is_active']
    list_filter = ['service_type', 'is_active', 'created_at']
    search_fields = ['name', 'contact', 'service_type']
    ordering = ['name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(EmergencyTracking)
class EmergencyTrackingAdmin(admin.ModelAdmin):
    """Admin configuration for EmergencyTracking model."""
    
    list_display = ['service_type', 'user', 'location', 'status', 'created_at']
    list_filter = ['status', 'service_type', 'created_at']
    search_fields = ['service_type', 'location', 'user__full_name']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']
