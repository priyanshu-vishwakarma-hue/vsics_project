#!/usr/bin/env python3
"""
Test script for forgot password functionality
"""

import requests
import json

BASE_URL = 'http://127.0.0.1:5000'

def test_forgot_password():
    """Test the forgot password functionality"""
    
    print("🔐 Testing forgot password functionality...\n")
    
    # Test with existing user email
    test_email = 'participant@example.com'
    
    print(f"📧 Testing forgot password for: {test_email}")
    
    forgot_data = {
        'email': test_email
    }
    
    response = requests.post(f'{BASE_URL}/api/auth/forgot-password', json=forgot_data)
    
    if response.status_code == 200:
        print("✅ Forgot password request successful!")
        print(f"Response: {response.json()}")
        print("\n📝 Check the backend console for the reset link (development mode)")
    else:
        print(f"❌ Forgot password failed: {response.text}")
        return False
    
    # Test with non-existent email
    print(f"\n📧 Testing forgot password for non-existent email...")
    
    forgot_data_invalid = {
        'email': 'nonexistent@example.com'
    }
    
    response = requests.post(f'{BASE_URL}/api/auth/forgot-password', json=forgot_data_invalid)
    
    if response.status_code == 200:
        print("✅ Forgot password request handled correctly (should always return success for security)")
        print(f"Response: {response.json()}")
    else:
        print(f"❌ Unexpected response: {response.text}")
    
    return True

if __name__ == '__main__':
    try:
        success = test_forgot_password()
        
        if success:
            print("\n🎉 Forgot password functionality test completed!")
            print("\n📋 Next steps:")
            print("1. Check the backend console for the reset link")
            print("2. Copy the reset link and test it in the browser")
            print("3. Try resetting the password with the new reset-password.html page")
        else:
            print("\n❌ Some tests failed!")
            
    except Exception as e:
        print(f"\n💥 Test failed with exception: {e}")