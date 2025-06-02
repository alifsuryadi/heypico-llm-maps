#!/usr/bin/env python3
"""
Complete testing script for HeyPico LLM Maps
"""
import requests
import json
import time
import sys

BASE_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_test(test_name, passed):
    status = f"{Colors.GREEN}✓ PASSED{Colors.END}" if passed else f"{Colors.RED}✗ FAILED{Colors.END}"
    print(f"{test_name}: {status}")

def test_health_check():
    """Test API health endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=5)
        data = response.json()
        passed = (
            response.status_code == 200 and 
            data.get("status") == "healthy" and
            data.get("services", {}).get("google_maps") == "connected"
        )
        print_test("Health Check", passed)
        if not passed:
            print(f"  Response: {json.dumps(data, indent=2)}")
        return passed
    except Exception as e:
        print_test("Health Check", False)
        print(f"  Error: {str(e)}")
        return False

def test_chat_basic():
    """Test basic chat functionality"""
    try:
        payload = {"message": "Halo, apa kabar?"}
        response = requests.post(f"{BASE_URL}/api/chat", json=payload, timeout=30)
        data = response.json()
        passed = response.status_code == 200 and "message" in data
        print_test("Basic Chat", passed)
        if not passed:
            print(f"  Response: {json.dumps(data, indent=2)}")
        return passed
    except Exception as e:
        print_test("Basic Chat", False)
        print(f"  Error: {str(e)}")
        return False

def test_location_search():
    """Test location search functionality"""
    try:
        payload = {"message": "Cari restoran sushi di Jakarta Selatan"}
        response = requests.post(f"{BASE_URL}/api/chat", json=payload, timeout=30)
        data = response.json()
        passed = (
            response.status_code == 200 and
            "locations" in data and
            len(data["locations"]) > 0 and
            "map_center" in data
        )
        print_test("Location Search", passed)
        if passed:
            print(f"  Found {len(data['locations'])} locations")
            for loc in data["locations"][:3]:
                print(f"  - {loc['name']} ({loc.get('rating', 'N/A')}⭐)")
        else:
            print(f"  Response: {json.dumps(data, indent=2)}")
        return passed
    except Exception as e:
        print_test("Location Search", False)
        print(f"  Error: {str(e)}")
        return False

def test_rate_limiting():
    """Test rate limiting"""
    try:
        # Send multiple requests quickly
        requests_sent = 0
        rate_limited = False
        
        for i in range(70):  # Try to exceed rate limit
            response = requests.post(
                f"{BASE_URL}/api/chat", 
                json={"message": f"Test {i}"}, 
                timeout=5
            )
            requests_sent += 1
            
            if response.status_code == 429:
                rate_limited = True
                break
        
        print_test("Rate Limiting", rate_limited)
        if rate_limited:
            print(f"  Rate limited after {requests_sent} requests")
        return rate_limited
    except Exception as e:
        print_test("Rate Limiting", False)
        print(f"  Error: {str(e)}")
        return False

def test_input_validation():
    """Test input validation"""
    test_cases = [
        {"message": ""},  # Empty message
        {"message": " " * 10},  # Whitespace only
        {"message": "a" * 501},  # Too long
    ]
    
    all_passed = True
    for i, payload in enumerate(test_cases):
        try:
            response = requests.post(f"{BASE_URL}/api/chat", json=payload, timeout=5)
            passed = response.status_code == 422  # Should be validation error
            if not passed:
                all_passed = False
        except:
            all_passed = False
    
    print_test("Input Validation", all_passed)
    return all_passed

def test_directions_api():
    """Test directions endpoint"""
    try:
        # First get a place
        payload = {"message": "Restoran padang terdekat"}
        response = requests.post(f"{BASE_URL}/api/chat", json=payload, timeout=30)
        data = response.json()
        
        if data.get("locations") and len(data["locations"]) > 0:
            place_id = data["locations"][0]["place_id"]
            
            # Test directions endpoint
            response = requests.get(f"{BASE_URL}/api/directions/{place_id}", timeout=10)
            dir_data = response.json()
            
            passed = (
                response.status_code == 200 and
                "url" in dir_data and
                dir_data["url"].startswith("https://www.google.com/maps/dir/")
            )
            print_test("Directions API", passed)
            if not passed:
                print(f"  Response: {json.dumps(dir_data, indent=2)}")
            return passed
        else:
            print_test("Directions API", False)
            print("  Could not get initial location")
            return False
    except Exception as e:
        print_test("Directions API", False)
        print(f"  Error: {str(e)}")
        return False

def test_frontend_accessibility():
    """Test if frontend is accessible"""
    try:
        response = requests.get(FRONTEND_URL, timeout=5)
        passed = response.status_code == 200 and "HeyPico AI" in response.text
        print_test("Frontend Accessibility", passed)
        return passed
    except Exception as e:
        print_test("Frontend Accessibility", False)
        print(f"  Error: {str(e)}")
        return False

def main():
    print(f"\n{Colors.BLUE}=== HeyPico LLM Maps - Complete Test Suite ==={Colors.END}\n")
    
    # Wait for services to be ready
    print("Waiting for services to initialize...")
    time.sleep(5)
    
    # Run all tests
    tests = [
        test_health_check,
        test_chat_basic,
        test_location_search,
        test_directions_api,
        test_input_validation,
        test_rate_limiting,
        test_frontend_accessibility
    ]
    
    results = []
    for test in tests:
        results.append(test())
        time.sleep(1)  # Small delay between tests
    
    # Summary
    passed = sum(results)
    total = len(results)
    
    print(f"\n{Colors.BLUE}=== Test Summary ==={Colors.END}")
    print(f"Total Tests: {total}")
    print(f"Passed: {Colors.GREEN}{passed}{Colors.END}")
    print(f"Failed: {Colors.RED}{total - passed}{Colors.END}")
    
    if passed == total:
        print(f"\n{Colors.GREEN}🎉 All tests passed! The application is ready.{Colors.END}")
        return 0
    else:
        print(f"\n{Colors.RED}❌ Some tests failed. Please check the logs.{Colors.END}")
        return 1

if __name__ == "__main__":
    sys.exit(main())