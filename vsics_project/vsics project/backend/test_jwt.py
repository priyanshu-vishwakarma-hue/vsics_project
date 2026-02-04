#!/usr/bin/env python3
"""Test JWT token generation and validation"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app, db
from app.models.user import User
from flask_jwt_extended import decode_token

app = create_app()

with app.app_context():
    # Get admin user
    user = User.query.filter_by(username='admin').first()
    
    if not user:
        print("❌ Admin user not found!")
        sys.exit(1)
    
    print(f"✅ Found user: {user.username} (ID: {user.id})")
    
    # Generate token
    token = user.get_jwt_token()
    print(f"\n🔑 Generated Token:")
    print(f"   {token[:50]}...")
    
    # Try to decode token
    try:
        decoded = decode_token(token)
        print(f"\n✅ Token decoded successfully:")
        print(f"   Identity: {decoded.get('sub')}")
        print(f"   Role: {decoded.get('role')}")
        print(f"   Type: {decoded.get('type')}")
        print(f"   Expires: {decoded.get('exp')}")
    except Exception as e:
        print(f"\n❌ Token decode failed: {e}")
    
    # Test with Flask-JWT-Extended
    from flask import Flask
    from flask_jwt_extended import jwt_required, get_jwt_identity, create_access_token
    
    test_app = Flask(__name__)
    test_app.config.from_object(app.config)
    
    from flask_jwt_extended import JWTManager
    jwt = JWTManager(test_app)
    
    @test_app.route('/test')
    @jwt_required()
    def test_route():
        user_id = get_jwt_identity()
        return {'user_id': user_id}
    
    with test_app.test_client() as client:
        # Test without token
        print("\n🧪 Testing without token:")
        response = client.get('/test')
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.get_json()}")
        
        # Test with token
        print("\n🧪 Testing with token:")
        response = client.get('/test', headers={'Authorization': f'Bearer {token}'})
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.get_json()}")
