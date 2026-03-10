import requests

# Base URL
BASE_URL = "http://127.0.0.1:5000"

# Test 1: Get Health Tips
print("=" * 50)
print("Test 1: Get Health Tips")
print("=" * 50)
response = requests.get(f"{BASE_URL}/api/health-tips")
print(response.json())
print()

# Test 2: Get Weather
print("=" * 50)
print("Test 2: Get Weather for New York")
print("=" * 50)
response = requests.get(f"{BASE_URL}/api/weather?city=New York")
print(response.json())
print()

# Test 3: Get Doctors
print("=" * 50)
print("Test 3: Get Doctors by Specialty")
print("=" * 50)
response = requests.get(f"{BASE_URL}/api/doctors?specialty=Cardiologist")
print(response.json())
print()

# Test 4: Search Medicines
print("=" * 50)
print("Test 4: Search Medicines")
print("=" * 50)
response = requests.get(f"{BASE_URL}/api/medicines?q=Aspirin")
print(response.json())
print()

# Test 5: POST Weather
print("=" * 50)
print("Test 5: POST Weather Request")
print("=" * 50)
response = requests.post(f"{BASE_URL}/api/weather", data={'city': 'London'})
print(response.json())
print()

print("All API tests completed!")
