"""
Test AWS SNS & DynamoDB Integration
"""

import requests
import json

BASE_URL = "http://127.0.0.1:5000"

print("\n" + "="*60)
print("AWS INTEGRATION TEST")
print("="*60 + "\n")

# Test 1: Check AWS Status
print("1. Checking AWS Connectivity...")
try:
    response = requests.get(f"{BASE_URL}/api/aws-status", timeout=5)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"   Error: {e}")

print("\n")

# Test 2: Subscribe to Notifications
print("2. Testing Notification Subscription...")
try:
    data = {
        'phone': '+1-555-123-4567',
        'email': 'user@example.com',
        'type': 'all'
    }
    response = requests.post(
        f"{BASE_URL}/api/subscribe-notifications",
        json=data,
        timeout=5
    )
    print(f"   Status: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"   Error: {e}")

print("\n")

# Test 3: Send Appointment SMS
print("3. Testing Appointment SMS Notification...")
try:
    data = {
        'phone': '+1-555-123-4567',
        'user_name': 'John Doe',
        'doctor': 'Dr. Smith',
        'date': '2026-03-15',
        'time': '10:00 AM'
    }
    response = requests.post(
        f"{BASE_URL}/api/send-appointment-sms",
        json=data,
        timeout=5
    )
    print(f"   Status: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"   Error: {e}")

print("\n")

# Test 4: Save Medical Record to DynamoDB
print("4. Testing DynamoDB Medical Record Save...")
try:
    data = {
        'record_type': 'Lab Test',
        'description': 'Blood test showing normal levels',
        'date': '2026-03-09',
        'doctor_notes': 'Patient is healthy'
    }
    response = requests.post(
        f"{BASE_URL}/api/medical-records-dynamodb",
        json=data,
        timeout=5
    )
    print(f"   Status: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"   Error: {e}")

print("\n")

# Test 5: Get Medical Records from DynamoDB
print("5. Testing DynamoDB Medical Record Retrieval...")
try:
    response = requests.get(
        f"{BASE_URL}/api/medical-records-dynamodb",
        timeout=5
    )
    print(f"   Status: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"   Error: {e}")

print("\n")

# Test 6: Send Medical Alert
print("6. Testing Medical Alert...")
try:
    data = {
        'type': 'Blood Pressure Alert',
        'message': 'High blood pressure detected. Please consult a doctor.',
        'severity': 'high'
    }
    response = requests.post(
        f"{BASE_URL}/api/send-medical-alert",
        json=data,
        timeout=5
    )
    print(f"   Status: {response.status_code}")
    print(f"   Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"   Error: {e}")

print("\n" + "="*60)
print("TEST COMPLETED!")
print("="*60 + "\n")
