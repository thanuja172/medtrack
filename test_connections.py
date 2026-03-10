"""
Comprehensive API Connection Testing
Tests all endpoints and connections
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://127.0.0.1:5000"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'

def print_header(text):
    print(f"\n{Colors.BLUE}{'='*60}{Colors.RESET}")
    print(f"{Colors.BLUE}{text:^60}{Colors.RESET}")
    print(f"{Colors.BLUE}{'='*60}{Colors.RESET}\n")

def print_success(text):
    print(f"{Colors.GREEN}✓ {text}{Colors.RESET}")

def print_error(text):
    print(f"{Colors.RED}✗ {text}{Colors.RESET}")

def print_info(text):
    print(f"{Colors.YELLOW}ℹ {text}{Colors.RESET}")

def test_connection(endpoint, method='GET', data=None, params=None):
    """Test a single API endpoint"""
    try:
        url = BASE_URL + endpoint
        
        if method == 'GET':
            response = requests.get(url, params=params, timeout=5)
        elif method == 'POST':
            response = requests.post(url, data=data, timeout=5)
        
        if response.status_code == 200 or response.status_code == 201:
            print_success(f"{method} {endpoint} - Status {response.status_code}")
            return True, response.json()
        else:
            print_error(f"{method} {endpoint} - Status {response.status_code}")
            return False, response.text
            
    except requests.exceptions.Timeout:
        print_error(f"{endpoint} - Request Timeout (5s)")
        return False, None
    except requests.exceptions.ConnectionError:
        print_error(f"{endpoint} - Connection Error (Server might be down)")
        return False, None
    except Exception as e:
        print_error(f"{endpoint} - {str(e)}")
        return False, None

def main():
    print_header("HEALTHCARE APP - API CONNECTION TEST")
    
    # Test 1: Server Health
    print_info("Testing server health...")
    success, response = test_connection('/health')
    if success:
        print(f"  Response: {json.dumps(response, indent=2)}")
    print()
    
    # Test 2: API Status
    print_info("Testing API status endpoint...")
    success, response = test_connection('/api/status')
    if success:
        print(f"  Response: {json.dumps(response, indent=2)}")
    print()
    
    # Test 3: Database Connection
    print_header("DATABASE TESTS")
    print_info("Testing database connectivity...")
    success, response = test_connection('/api/status')
    if success and 'database' in response:
        if 'connected' in response['database']:
            print_success(response['database'])
        else:
            print_error(response['database'])
    print()
    
    # Test 4: Health Tips API
    print_header("API ENDPOINTS TESTS")
    print_info("Testing health tips endpoint...")
    success, response = test_connection('/api/health-tips')
    if success:
        print(f"  Tip: {response.get('tip', 'N/A')}")
    print()
    
    # Test 5: Weather API
    print_info("Testing weather endpoint...")
    success, response = test_connection('/api/weather?city=New%20York')
    if success:
        if 'error' not in response:
            print_success("Weather API is working!")
        else:
            print_error(f"Weather API error: {response['error']}")
    else:
        print_error("Weather API connection failed")
    print()
    
    # Test 6: Doctors API
    print_info("Testing doctors endpoint...")
    success, response = test_connection('/api/doctors?specialty=Cardiologist')
    if success:
        print_success("Doctors API endpoint is accessible")
    else:
        print_error("Doctors API connection failed")
    print()
    
    # Test 7: Medicines API
    print_info("Testing medicines search...")
    success, response = test_connection('/api/medicines?q=Aspirin')
    if success:
        print_success("Medicines API endpoint is accessible")
    else:
        print_error("Medicines API connection failed")
    print()
    
    # Test 8: POST Request
    print_header("POST REQUEST TESTS")
    print_info("Testing POST weather request...")
    success, response = test_connection('/api/weather', method='POST', data={'city': 'London'})
    if success:
        print_success("POST request is working")
    else:
        print_error("POST request failed")
    print()
    
    # Summary
    print_header("TEST SUMMARY")
    print_success("All basic tests completed!")
    print_info("✓ = API Connected & Working")
    print_info("✗ = API Not Connected or Error")
    print_info("If server is not running, start it with: python app.py")
    print()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Test interrupted by user{Colors.RESET}")
    except Exception as e:
        print(f"\n{Colors.RED}Error: {str(e)}{Colors.RESET}")
