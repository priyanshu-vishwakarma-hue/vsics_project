#!/usr/bin/env python3
"""
Test script for participant profile functionality
"""

import requests
import json

BASE_URL = 'http://127.0.0.1:5000'

def test_profile_functionality():
    """Test the profile endpoints"""
    
    # First, login to get a token
    login_data = {
        'username': 'participant',
        'password': 'Parti123!'
    }
    
    print("🔐 Testing login...")
    login_response = requests.post(f'{BASE_URL}/api/auth/login', json=login_data)
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.text}")
        return False
    
    token = login_response.json()['token']
    headers = {'Authorization': f'Bearer {token}'}
    
    print("✅ Login successful")
    
    # Test getting profile
    print("\n📋 Testing get profile...")
    profile_response = requests.get(f'{BASE_URL}/api/auth/profile', headers=headers)
    
    if profile_response.status_code != 200:
        print(f"❌ Get profile failed: {profile_response.text}")
        return False
    
    profile_data = profile_response.json()['user']
    print(f"✅ Profile retrieved: {profile_data['first_name']} {profile_data['last_name']}")
    
    # Test getting profile stats
    print("\n📊 Testing profile stats...")
    stats_response = requests.get(f'{BASE_URL}/api/auth/profile/stats', headers=headers)
    
    if stats_response.status_code != 200:
        print(f"❌ Get stats failed: {stats_response.text}")
        return False
    
    stats_data = stats_response.json()
    print(f"✅ Stats retrieved: {stats_data}")
    
    # Test updating profile
    print("\n✏️ Testing profile update...")
    update_data = {
        'first_name': profile_data['first_name'],
        'last_name': profile_data['last_name'],
        'phone': '+1 (555) 123-4567',
        'bio': 'Updated bio for testing',
        'skills': ['Python', 'JavaScript', 'Testing'],
        'interests': ['Programming', 'Music', 'Sports'],
        'emergency_contact': {
            'name': 'Emergency Contact',
            'relationship': 'Parent',
            'phone': '+1 (555) 987-6543',
            'email': 'emergency@example.com'
        },
        'preferences': {
            'event_types': {
                'cultural': True,
                'technical': True,
                'sports': False,
                'academic': True
            },
            'notifications': {
                'email': True,
                'sms': False,
                'event_reminders': True,
                'certificates': True
            }
        }
    }
    
    update_response = requests.put(f'{BASE_URL}/api/auth/profile', json=update_data, headers=headers)
    
    if update_response.status_code != 200:
        print(f"❌ Profile update failed: {update_response.text}")
        return False
    
    updated_profile = update_response.json()['user']
    print(f"✅ Profile updated successfully")
    print(f"   Phone: {updated_profile.get('phone', 'N/A')}")
    print(f"   Bio: {updated_profile.get('bio', 'N/A')}")
    print(f"   Skills: {updated_profile.get('skills', [])}")
    print(f"   Interests: {updated_profile.get('interests', [])}")
    
    return True

if __name__ == '__main__':
    print("🚀 Testing participant profile functionality...\n")
    
    try:
        success = test_profile_functionality()
        
        if success:
            print("\n🎉 All profile tests passed!")
        else:
            print("\n❌ Some tests failed!")
            
    except Exception as e:
        print(f"\n💥 Test failed with exception: {e}")