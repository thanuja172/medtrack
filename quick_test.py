"""
Quick Test to Verify Healthcare App
"""

import requests
import time

# Give server time to start
time.sleep(2)

BASE_URL = "http://127.0.0.1:5000"

print("\n" + "="*60)
print("HEALTHCARE APP - QUICK OUTPUT TEST")
print("="*60 + "\n")

# Test 1: Health Check
print("1. Testing Health Endpoint...")
try:
    response = requests.get(f"{BASE_URL}/health", timeout=5)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
except Exception as e:
    print(f"   Error: {e}")

print()

# Test 2: API Status
print("2. Testing API Status...")
try:
    response = requests.get(f"{BASE_URL}/api/status", timeout=5)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
except Exception as e:
    print(f"   Error: {e}")

print()

# Test 3: Health Tips
print("3. Testing Health Tips API...")
try:
    response = requests.get(f"{BASE_URL}/api/health-tips", timeout=5)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
except Exception as e:
    print(f"   Error: {e}")

print()

# Test 4: Home Page
print("4. Testing Home Page...")
try:
    response = requests.get(f"{BASE_URL}/", timeout=5)
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        print(f"   ✓ Home page loaded successfully")
        if 'Healthcare' in response.text:
            print(f"   ✓ Content found in response")
except Exception as e:
    print(f"   Error: {e}")

print()

# Test 5: Login Page
print("5. Testing Login Page...")
try:
    response = requests.get(f"{BASE_URL}/login", timeout=5)
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        print(f"   ✓ Login page loaded successfully")
except Exception as e:
    print(f"   Error: {e}")

print()
print("="*60)
print("TEST COMPLETED!")
print("="*60 + "\n")

print("If all tests show Status 200 and ✓, your app is working!")
print("\nAccess the app at: http://127.0.0.1:5000/")
