"""
Seed script to populate the database with sample data for testing.
Run this script with: python seed_data.py
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from api.models import User, Report, Comment, Alert, ServiceProvider, EmergencyTracking
from django.utils import timezone


def create_users():
    """Create sample users."""
    print("Creating users...")
    
    users_data = [
        {
            'phone': '9841234567',
            'full_name': 'Ram Bahadur',
            'address': 'Kathmandu, Nepal',
            'id_type': 'citizenship',
            'id_number': '12-34-56-789',
            'password': 'password123'
        },
        {
            'phone': '9803456789',
            'full_name': 'Sita Sharma',
            'address': 'Lalitpur, Nepal',
            'id_type': 'citizenship',
            'id_number': '23-45-67-890',
            'password': 'password123'
        },
        {
            'phone': '9860123456',
            'full_name': 'Hari Krishna',
            'address': 'Bhaktapur, Nepal',
            'id_type': 'passport',
            'id_number': 'NP1234567',
            'password': 'password123'
        }
    ]
    
    users = []
    for user_data in users_data:
        password = user_data.pop('password')
        user, created = User.objects.get_or_create(
            phone=user_data['phone'],
            defaults=user_data
        )
        if created:
            user.set_password(password)
            user.save()
            print(f"  ✓ Created user: {user.full_name}")
        else:
            print(f"  - User already exists: {user.full_name}")
        users.append(user)
    
    return users


def create_reports(users):
    """Create sample reports."""
    print("\nCreating reports...")
    
    reports_data = [
        {
            'user': users[0],
            'type': 'civic_issue',
            'title': 'Broken Road in Kathmandu',
            'description': 'Huge pothole near the main market causing traffic jams. This has been an issue for over 2 weeks now.',
            'status': 'pending',
            'location': 'Kathmandu, Bagmati',
            'latitude': 27.7172,
            'longitude': 85.3240,
            'image': 'https://via.placeholder.com/600x400',
        },
        {
            'user': users[1],
            'type': 'emergency',
            'title': 'Fire Outbreak',
            'description': 'Fire reported in a residential building. Immediate assistance required.',
            'status': 'resolved',
            'location': 'Lalitpur, Bagmati',
            'latitude': 27.6710,
            'longitude': 85.3240,
            'image': 'https://via.placeholder.com/600x400',
        },
        {
            'user': users[2],
            'type': 'civic_issue',
            'title': 'Garbage Pileup',
            'description': 'Garbage not collected for 3 days. Creating health hazard in the area.',
            'status': 'in_progress',
            'location': 'Bhaktapur, Bagmati',
            'latitude': 27.6710,
            'longitude': 85.4298,
            'image': 'https://via.placeholder.com/600x400',
        },
        {
            'user': users[0],
            'type': 'civic_issue',
            'title': 'Street Light Not Working',
            'description': 'Multiple street lights are not working in the area, making it unsafe at night.',
            'status': 'pending',
            'location': 'Kathmandu, Bagmati',
            'latitude': 27.7172,
            'longitude': 85.3240,
        },
        {
            'user': users[1],
            'type': 'civic_issue',
            'title': 'Water Supply Issue',
            'description': 'No water supply for the past 2 days in our locality.',
            'status': 'pending',
            'location': 'Lalitpur, Bagmati',
            'latitude': 27.6710,
            'longitude': 85.3240,
        }
    ]
    
    reports = []
    for report_data in reports_data:
        report, created = Report.objects.get_or_create(
            title=report_data['title'],
            user=report_data['user'],
            defaults=report_data
        )
        if created:
            print(f"  ✓ Created report: {report.title}")
        else:
            print(f"  - Report already exists: {report.title}")
        reports.append(report)
    
    return reports


def create_comments(users, reports):
    """Create sample comments."""
    print("\nCreating comments...")
    
    comments_data = [
        {
            'report': reports[0],
            'user': users[1],
            'content': 'This is a serious issue that needs immediate attention!'
        },
        {
            'report': reports[0],
            'user': users[2],
            'content': 'I have also noticed this problem. It\'s getting worse every day.'
        },
        {
            'report': reports[2],
            'user': users[0],
            'content': 'The municipality should take action on this immediately.'
        },
        {
            'report': reports[1],
            'user': users[2],
            'content': 'Glad to hear this was resolved quickly!'
        }
    ]
    
    for comment_data in comments_data:
        comment, created = Comment.objects.get_or_create(
            report=comment_data['report'],
            user=comment_data['user'],
            content=comment_data['content']
        )
        if created:
            print(f"  ✓ Created comment on: {comment.report.title}")
        else:
            print(f"  - Comment already exists")


def create_alerts():
    """Create sample alerts."""
    print("\nCreating alerts...")
    
    alerts_data = [
        {
            'type': 'flood',
            'title': 'Heavy Rainfall Warning',
            'description': 'Heavy rainfall expected in the next 24 hours. Stay safe and avoid low-lying areas.',
            'level': 'high',
            'location': 'Kathmandu Valley',
        },
        {
            'type': 'landslide',
            'title': 'Landslide Risk',
            'description': 'Risk of landslide in hilly areas due to continuous rain. Avoid traveling to hilly regions.',
            'level': 'medium',
            'location': 'Hilly regions of Bagmati',
        },
        {
            'type': 'earthquake',
            'title': 'Earthquake Preparedness',
            'description': 'Minor tremors detected. Please ensure you know the safety procedures.',
            'level': 'low',
        }
    ]
    
    for alert_data in alerts_data:
        alert, created = Alert.objects.get_or_create(
            title=alert_data['title'],
            defaults=alert_data
        )
        if created:
            print(f"  ✓ Created alert: {alert.title}")
        else:
            print(f"  - Alert already exists: {alert.title}")


def create_service_providers():
    """Create sample service providers."""
    print("\nCreating service providers...")
    
    providers_data = [
        {
            'name': 'City Care Services',
            'service_type': 'water',
            'contact': '9841111111',
            'rating': 4.8,
            'distance': '1.2 km',
            'price_range': '$$',
            'image': 'https://via.placeholder.com/200',
            'latitude': 27.7172,
            'longitude': 85.3240,
        },
        {
            'name': 'Quick Fix Solutions',
            'service_type': 'mechanic',
            'contact': '9803222222',
            'rating': 4.5,
            'distance': '2.5 km',
            'price_range': '$',
            'image': 'https://via.placeholder.com/200',
            'latitude': 27.7100,
            'longitude': 85.3200,
        },
        {
            'name': 'Reliable Helpers',
            'service_type': 'safety_tank',
            'contact': '9860333333',
            'rating': 4.2,
            'distance': '3.0 km',
            'price_range': '$$$',
            'image': 'https://via.placeholder.com/200',
            'latitude': 27.7050,
            'longitude': 85.3150,
        },
        {
            'name': 'Nepal Police - Kathmandu',
            'service_type': 'police',
            'contact': '100',
            'rating': 5.0,
            'distance': '0.5 km',
            'latitude': 27.7172,
            'longitude': 85.3240,
        },
        {
            'name': 'Ambulance Service Nepal',
            'service_type': 'ambulance',
            'contact': '102',
            'rating': 4.9,
            'distance': '1.0 km',
            'latitude': 27.7172,
            'longitude': 85.3240,
        },
        {
            'name': 'Fire Brigade - Kathmandu',
            'service_type': 'fire',
            'contact': '101',
            'rating': 4.8,
            'distance': '0.8 km',
            'latitude': 27.7172,
            'longitude': 85.3240,
        }
    ]
    
    for provider_data in providers_data:
        provider, created = ServiceProvider.objects.get_or_create(
            name=provider_data['name'],
            defaults=provider_data
        )
        if created:
            print(f"  ✓ Created provider: {provider.name}")
        else:
            print(f"  - Provider already exists: {provider.name}")


def main():
    """Main function to seed all data."""
    print("\n" + "="*50)
    print("🌱 Seeding Database with Sample Data")
    print("="*50 + "\n")
    
    # Create data
    users = create_users()
    reports = create_reports(users)
    create_comments(users, reports)
    create_alerts()
    create_service_providers()
    
    print("\n" + "="*50)
    print("✅ Database seeding completed successfully!")
    print("="*50 + "\n")
    
    print("Sample credentials:")
    print("  Phone: 9841234567")
    print("  Password: password123")
    print()


if __name__ == '__main__':
    main()
