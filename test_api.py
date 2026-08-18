"""
Automated Test Script for MegaMart ERP Authorization & CORS Security
Run this script to automatically test all authorization and CORS scenarios
"""

import requests
import json
from typing import Dict, Tuple
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000"
VALID_ORIGIN = "https://internal.megamart.com"
INVALID_ORIGIN = "https://evil-attacker.xyz"

# Colors for console output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_test_header(test_num: int, description: str):
    """Print test case header"""
    print(f"\n{Colors.BOLD}{Colors.HEADER}{'='*80}{Colors.ENDC}")
    print(f"{Colors.BOLD}TEST CASE {test_num}: {description}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.HEADER}{'='*80}{Colors.ENDC}")


def print_success(message: str):
    """Print success message"""
    print(f"{Colors.OKGREEN}✓ {message}{Colors.ENDC}")


def print_failure(message: str):
    """Print failure message"""
    print(f"{Colors.FAIL}✗ {message}{Colors.ENDC}")


def print_info(message: str):
    """Print info message"""
    print(f"{Colors.OKCYAN}ℹ {message}{Colors.ENDC}")


def test_authorization_basic(role: str, endpoint: str, expected_status: int, allowed_roles: list = None) -> Tuple[bool, Dict]:
    """Test basic authorization"""
    headers = {
        "X-User-Role": role,
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(f"{BASE_URL}{endpoint}", headers=headers)
        passed = response.status_code == expected_status
        
        print_info(f"Request: GET {endpoint}")
        print_info(f"Header X-User-Role: {role}")
        print_info(f"Expected Status: {expected_status}, Actual: {response.status_code}")
        
        if response.status_code in [200, 403, 400, 401]:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if passed:
            print_success(f"Test passed with status {response.status_code}")
        else:
            print_failure(f"Test failed. Expected {expected_status}, got {response.status_code}")
        
        return passed, response.json()
    except requests.exceptions.ConnectionError:
        print_failure("Cannot connect to server. Make sure FastAPI is running on port 8000")
        return False, {}
    except Exception as e:
        print_failure(f"Error: {str(e)}")
        return False, {}


def test_missing_header(endpoint: str) -> bool:
    """Test request without X-User-Role header"""
    headers = {"Content-Type": "application/json"}
    
    try:
        response = requests.get(f"{BASE_URL}{endpoint}", headers=headers)
        passed = response.status_code == 401
        
        print_info(f"Request: GET {endpoint} (NO X-User-Role header)")
        print_info(f"Expected Status: 401, Actual: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if passed:
            print_success("Header validation working correctly")
        else:
            print_failure(f"Expected 401, got {response.status_code}")
        
        return passed
    except Exception as e:
        print_failure(f"Error: {str(e)}")
        return False


def test_invalid_role(endpoint: str) -> bool:
    """Test request with invalid role"""
    headers = {
        "X-User-Role": "INVALID_ROLE",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(f"{BASE_URL}{endpoint}", headers=headers)
        passed = response.status_code == 400
        
        print_info(f"Request: GET {endpoint}")
        print_info(f"Header X-User-Role: INVALID_ROLE")
        print_info(f"Expected Status: 400, Actual: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if passed:
            print_success("Invalid role detection working correctly")
        else:
            print_failure(f"Expected 400, got {response.status_code}")
        
        return passed
    except Exception as e:
        print_failure(f"Error: {str(e)}")
        return False


def test_cors_headers(origin: str, expected_cors: bool) -> Tuple[bool, Dict]:
    """Test CORS headers"""
    headers = {
        "X-User-Role": "ADMIN",
        "Origin": origin,
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(f"{BASE_URL}/api/v1/profile", headers=headers)
        
        cors_origin = response.headers.get("access-control-allow-origin")
        has_cors = cors_origin is not None
        
        print_info(f"Request: GET /api/v1/profile")
        print_info(f"Origin: {origin}")
        print_info(f"Expected CORS headers: {expected_cors}")
        print_info(f"CORS headers present: {has_cors}")
        
        print("\nResponse Headers (CORS-related):")
        for key, value in response.headers.items():
            if 'access-control' in key.lower() or 'allow' in key.lower():
                print(f"  {key}: {value}")
        
        if expected_cors:
            if has_cors and origin in cors_origin:
                print_success(f"CORS headers correctly sent for origin: {origin}")
                passed = True
            else:
                print_failure(f"Expected CORS headers for {origin}, but got: {cors_origin}")
                passed = False
        else:
            if not has_cors:
                print_success(f"CORS headers correctly NOT sent for invalid origin: {origin}")
                passed = True
            else:
                print_failure(f"CORS headers should NOT be sent for {origin}, but got: {cors_origin}")
                passed = False
        
        return passed, {"cors_origin": cors_origin, "status": response.status_code}
    except Exception as e:
        print_failure(f"Error: {str(e)}")
        return False, {}


def test_cors_preflight(origin: str, expected_success: bool) -> bool:
    """Test CORS preflight OPTIONS request"""
    headers = {
        "Origin": origin,
        "Access-Control-Request-Method": "GET",
        "Access-Control-Request-Headers": "X-User-Role"
    }
    
    try:
        response = requests.options(f"{BASE_URL}/api/v1/profile", headers=headers)
        
        cors_origin = response.headers.get("access-control-allow-origin")
        has_cors = cors_origin is not None
        
        print_info(f"Request: OPTIONS /api/v1/profile (Preflight)")
        print_info(f"Origin: {origin}")
        print_info(f"Expected CORS success: {expected_success}")
        
        print("\nResponse Headers (CORS-related):")
        for key, value in response.headers.items():
            if 'access-control' in key.lower():
                print(f"  {key}: {value}")
        
        if expected_success:
            if has_cors and origin in cors_origin:
                print_success(f"Preflight passed for origin: {origin}")
                passed = True
            else:
                print_failure(f"Preflight failed for {origin}")
                passed = False
        else:
            if not has_cors:
                print_success(f"Preflight correctly failed for invalid origin: {origin}")
                passed = True
            else:
                print_failure(f"Preflight should fail for {origin}, but got CORS headers")
                passed = False
        
        return passed
    except Exception as e:
        print_failure(f"Error: {str(e)}")
        return False


def main():
    """Run all tests"""
    print(f"\n{Colors.BOLD}{Colors.HEADER}")
    print("╔" + "="*78 + "╗")
    print("║" + " "*20 + "MegaMart ERP - Automated Test Suite" + " "*24 + "║")
    print("║" + " "*15 + "Authorization (RBAC) & CORS Security" + " "*27 + "║")
    print("╚" + "="*78 + "╝")
    print(f"{Colors.ENDC}")
    
    print_info(f"Test Server: {BASE_URL}")
    print_info(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    results = {}
    
    # Test 1: STAFF accessing ADMIN-only endpoint
    print_test_header(1, "STAFF accessing /api/v1/system/settings (ADMIN only)")
    results["test_1"] = test_authorization_basic("STAFF", "/api/v1/system/settings", 403)[0]
    
    # Test 2: ADMIN accessing ADMIN-only endpoint
    print_test_header(2, "ADMIN accessing /api/v1/system/settings (Success)")
    results["test_2"] = test_authorization_basic("ADMIN", "/api/v1/system/settings", 200)[0]
    
    # Test 3: HR accessing salary/modify endpoint
    print_test_header(3, "HR accessing /api/v1/salary/modify (Success)")
    results["test_3"] = test_authorization_basic("HR", "/api/v1/salary/modify", 200)[0]
    
    # Test 4: STAFF accessing salary/modify endpoint
    print_test_header(4, "STAFF accessing /api/v1/salary/modify (Permission Denied)")
    results["test_4"] = test_authorization_basic("STAFF", "/api/v1/salary/modify", 403)[0]
    
    # Test 5: ADMIN accessing public endpoint
    print_test_header(5, "ADMIN accessing /api/v1/profile (Public)")
    results["test_5"] = test_authorization_basic("ADMIN", "/api/v1/profile", 200)[0]
    
    # Test 6: HR accessing public endpoint
    print_test_header(6, "HR accessing /api/v1/profile (Public)")
    results["test_6"] = test_authorization_basic("HR", "/api/v1/profile", 200)[0]
    
    # Test 7: STAFF accessing public endpoint
    print_test_header(7, "STAFF accessing /api/v1/profile (Public)")
    results["test_7"] = test_authorization_basic("STAFF", "/api/v1/profile", 200)[0]
    
    # Test 8: Missing X-User-Role header
    print_test_header(8, "Request without X-User-Role header")
    results["test_8"] = test_missing_header("/api/v1/profile")
    
    # Test 9: Invalid role
    print_test_header(9, "Request with invalid role")
    results["test_9"] = test_invalid_role("/api/v1/profile")
    
    # Test 10: CORS headers with valid origin
    print_test_header(10, "CORS headers with valid origin (internal.megamart.com)")
    results["test_10"] = test_cors_headers(VALID_ORIGIN, expected_cors=True)[0]
    
    # Test 11: CORS headers with invalid origin
    print_test_header(11, "CORS headers with invalid origin (evil-attacker.xyz)")
    results["test_11"] = test_cors_headers(INVALID_ORIGIN, expected_cors=False)[0]
    
    # Test 12: CORS preflight with valid origin
    print_test_header(12, "CORS preflight with valid origin")
    results["test_12"] = test_cors_preflight(VALID_ORIGIN, expected_success=True)
    
    # Test 13: CORS preflight with invalid origin
    print_test_header(13, "CORS preflight with invalid origin")
    results["test_13"] = test_cors_preflight(INVALID_ORIGIN, expected_success=False)
    
    # Summary
    print(f"\n{Colors.BOLD}{Colors.HEADER}{'='*80}{Colors.ENDC}")
    print(f"{Colors.BOLD}TEST SUMMARY{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.HEADER}{'='*80}{Colors.ENDC}")
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    failed = total - passed
    
    print(f"\nTotal Tests: {total}")
    print_success(f"Passed: {passed}")
    if failed > 0:
        print_failure(f"Failed: {failed}")
    else:
        print_success("All tests passed!")
    
    print(f"\nPass Rate: {(passed/total)*100:.1f}%")
    
    # Detailed results
    print(f"\n{Colors.BOLD}Detailed Results:{Colors.ENDC}")
    for test_name, result in results.items():
        status = f"{Colors.OKGREEN}PASS{Colors.ENDC}" if result else f"{Colors.FAIL}FAIL{Colors.ENDC}"
        print(f"  {test_name}: {status}")
    
    print(f"\n{Colors.BOLD}{Colors.HEADER}{'='*80}{Colors.ENDC}")
    print_info(f"End Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{Colors.ENDC}\n")
    
    return failed == 0


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)
