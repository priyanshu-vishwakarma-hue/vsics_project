import requests
import json

url = "http://127.0.0.1:5000/api/auth/login"
headers = {"Content-Type": "application/json"}
data = {"username": "admin", "password": "Admin123!"}

print(f"Testing login to {url}")
print(f"Data: {data}")

response = requests.post(url, headers=headers, json=data)

print(f"\nStatus Code: {response.status_code}")
print(f"Response Headers: {dict(response.headers)}")
print(f"Response Body: {response.text}")

if response.status_code == 200:
    print("\n✅ Login successful!")
    print(f"Token: {response.json().get('token', 'N/A')}")
else:
    print(f"\n❌ Login failed: {response.text}")
