#!/usr/bin/env python
"""
Script to create admin users for the Emergency Alert System
Run this with: python manage.py shell < create_admin_users.py
"""

from django.contrib.auth.models import User
from alerts.models import UserProfile

# Create a superuser (if not exists)
if not User.objects.filter(username='admin').exists():
    superuser = User.objects.create_superuser(
        username='admin',
        email='admin@emergency.local',
        password='admin123',
        first_name='System',
        last_name='Administrator'
    )
    UserProfile.objects.create(
        user=superuser,
        user_type='admin',
        phone_number='+1234567890',
        emergency_contact='Emergency Services'
    )
    print(f"✅ Created superuser: {superuser.username}")
else:
    print("ℹ️  Superuser 'admin' already exists")

# Create a teacher/caregiver user
if not User.objects.filter(username='teacher').exists():
    teacher = User.objects.create_user(
        username='teacher',
        email='teacher@school.local',
        password='teacher123',
        first_name='Jane',
        last_name='Teacher',
        is_staff=True  # Allow Django admin access
    )
    UserProfile.objects.create(
        user=teacher,
        user_type='teacher',
        phone_number='+1234567891',
        emergency_contact='School Office'
    )
    print(f"✅ Created teacher: {teacher.username}")
else:
    print("ℹ️  Teacher 'teacher1' already exists")

# Create another teacher/caregiver user
if not User.objects.filter(username='caregiver1').exists():
    caregiver = User.objects.create_user(
        username='caregiver1',
        email='caregiver1@care.local',
        password='care123',
        first_name='John',
        last_name='Caregiver',
        is_staff=True  # Allow Django admin access
    )
    UserProfile.objects.create(
        user=caregiver,
        user_type='teacher',  # Teachers and caregivers use same type
        phone_number='+1234567892',
        emergency_contact='Care Facility'
    )
    print(f"✅ Created caregiver: {caregiver.username}")
else:
    print("ℹ️  Caregiver 'caregiver1' already exists")

# Create a student user for testing
if not User.objects.filter(username='student1').exists():
    student = User.objects.create_user(
        username='student1',
        email='student1@school.local',
        password='student123',
        first_name='Alice',
        last_name='Student'
    )
    UserProfile.objects.create(
        user=student,
        user_type='student',
        phone_number='+1234567893',
        emergency_contact='Parent: +1234567894'
    )
    print(f"✅ Created student: {student.username}")
else:
    print("ℹ️  Student 'student1' already exists")

print("\n🎉 User setup complete!")
print("\n📋 Login Credentials:")
print("─" * 50)
print("🔐 SUPERUSER (Django Admin + React Dashboard):")
print("   Username: admin")
print("   Password: admin123")
print("\n👩‍🏫 TEACHER (Django Admin + React Dashboard):")
print("   Username: teacher1")
print("   Password: teacher123")
print("\n👨‍⚕️ CAREGIVER (Django Admin + React Dashboard):")
print("   Username: caregiver1")
print("   Password: care123")
print("\n👩‍🎓 STUDENT (Mobile App only):")
print("   Username: student1")
print("   Password: student123")
print("\n🌐 Access URLs:")
print("   Django Admin: http://localhost:8000/admin/")
print("   React Dashboard: http://localhost:5173/")