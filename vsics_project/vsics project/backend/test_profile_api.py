#!/usr/bin/env python3
"""Test profile API with JWT authentication"""

import requests
import json

API_BASE = "http://127.0.0.1:5000/api"

print("🧪 Testing Profile API with JWT Authentication\n")

# Step 1: Login
print("1️⃣ Logging in as admin...")
login_response = requests.post(
    f"{API_BASE}/auth/login",
    json={"username": "admin", "password": "Admin123!"},
    headers={"Content-Type": "application/json"}
)

print(f"   Status: {login_response.status_code}")

if login_response.status_code == 200:
    login_data = login_response.json()
    token = login_data.get('token')
    print(f"   ✅ Login successful!")
    print(f"   Token: {token[:50]}...")
    print(f"   User: {login_data['user']['first_name']} {login_data['user']['last_name']}")
    print(f"   Role: {login_data['user']['role']}")
    
    # Step 2: Get Profile
    print("\n2️⃣ Getting profile with JWT token...")
    profile_response = requests.get(
        f"{API_BASE}/auth/profile",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
    )
    
    print(f"   Status: {profile_response.status_code}")
    
    if profile_response.status_code == 200:
        profile_data = profile_response.json()
        print(f"   ✅ Profile retrieved successfully!")
        print(f"   User: {profile_data['user']['first_name']} {profile_data['user']['last_name']}")
        print(f"   Email: {profile_data['user']['email']}")
        print(f"   Role: {profile_data['user']['role']}")
        print("\n✅ ALL TESTS PASSED! JWT authentication is working correctly.")
    else:
        print(f"   ❌ Profile request failed!")
        print(f"   Response: {profile_response.text}")
else:
    print(f"   ❌ Login failed!")
    print(f"   Response: {login_response.text}")
