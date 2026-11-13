"""
AI-Generated API Smoke Tests for AuthService
Tests cover the main login endpoint with various scenarios.
Generated with Claude to verify authentication API behavior.
"""

import json
import os
import pytest
import requests
from typing import Dict, Any

# Configuration
BASE_URL = os.getenv('API_URL', 'http://localhost:3000')
REQUEST_TIMEOUT = 10

# Test data
VALID_USER = {
    'email': 'test@test.com',
    'password': 'password123'
}

VALID_ADMIN = {
    'email': 'admin@test.com',
    'password': 'adminpass'
}

BLOCKED_USER = {
    'email': 'blocked@test.com',
    'password': 'password123'
}

NONEXISTENT_USER = {
    'email': 'nonexistent@test.com',
    'password': 'password123'
}


class TestHealthEndpoint:
    """Test the health check endpoint."""

    def test_health_endpoint_returns_200(self):
        """Verify health endpoint is accessible and returns 200."""
        response = requests.get(
            f'{BASE_URL}/health',
            timeout=REQUEST_TIMEOUT
        )
        assert response.status_code == 200
        data = response.json()
        assert 'status' in data
        assert data['status'] == 'ok'

    def test_health_endpoint_has_timestamp(self):
        """Verify health endpoint returns timestamp."""
        response = requests.get(
            f'{BASE_URL}/health',
            timeout=REQUEST_TIMEOUT
        )
        data = response.json()
        assert 'timestamp' in data
        assert len(data['timestamp']) > 0


class TestLoginSuccessful:
    """Test successful login scenarios."""

    def test_login_with_valid_credentials_returns_200(self):
        """Test 1: Successful login with valid email and password."""
        response = requests.post(
            f'{BASE_URL}/login',
            json=VALID_USER,
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        assert response.status_code == 200
        data = response.json()
        assert data['success'] is True
        assert 'message' in data
        assert data['message'] == 'Login successful'

    def test_login_response_contains_user_data(self):
        """Verify successful login includes user information."""
        response = requests.post(
            f'{BASE_URL}/login',
            json=VALID_USER,
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        data = response.json()
        assert 'user' in data
        user = data['user']
        assert 'id' in user
        assert 'email' in user
        assert user['email'] == VALID_USER['email']
        assert 'status' in user
        assert user['status'] == 'active'

    def test_login_user_id_is_not_empty(self):
        """Verify returned user ID is valid."""
        response = requests.post(
            f'{BASE_URL}/login',
            json=VALID_USER,
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        data = response.json()
        assert data['user']['id'] is not None
        assert data['user']['id'] > 0

    def test_login_with_admin_credentials(self):
        """Test successful login with admin account."""
        response = requests.post(
            f'{BASE_URL}/login',
            json=VALID_ADMIN,
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        assert response.status_code == 200
        data = response.json()
        assert data['success'] is True


class TestLoginInvalidPassword:
    """Test login with invalid password scenarios."""

    def test_login_with_invalid_password_returns_401(self):
        """Test 2: Invalid password is rejected with 401."""
        response = requests.post(
            f'{BASE_URL}/login',
            json={
                'email': VALID_USER['email'],
                'password': 'wrongpassword'
            },
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        assert response.status_code == 401
        data = response.json()
        assert 'error' in data

    def test_login_invalid_password_returns_error_message(self):
        """Verify error message for invalid password."""
        response = requests.post(
            f'{BASE_URL}/login',
            json={
                'email': VALID_USER['email'],
                'password': 'wrongpassword'
            },
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        data = response.json()
        assert data['error'] == 'Invalid email or password'

    def test_login_invalid_password_no_token_issued(self):
        """Verify no valid token/session issued on wrong password."""
        response = requests.post(
            f'{BASE_URL}/login',
            json={
                'email': VALID_USER['email'],
                'password': 'wrongpassword'
            },
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        data = response.json()
        assert 'user' not in data
        assert 'success' not in data or data.get('success') is not True


class TestLoginNonexistentUser:
    """Test login with nonexistent user scenarios."""

    def test_login_nonexistent_user_returns_401(self):
        """Test 3: Nonexistent user is rejected with 401."""
        response = requests.post(
            f'{BASE_URL}/login',
            json=NONEXISTENT_USER,
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        assert response.status_code == 401
        data = response.json()
        assert 'error' in data

    def test_login_nonexistent_user_returns_generic_error(self):
        """Verify generic error message for nonexistent user (no user enumeration)."""
        response = requests.post(
            f'{BASE_URL}/login',
            json=NONEXISTENT_USER,
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        data = response.json()
        # Same error as invalid password to prevent user enumeration
        assert data['error'] == 'Invalid email or password'

    def test_login_nonexistent_user_no_auth_data(self):
        """Verify no authentication data returned for nonexistent user."""
        response = requests.post(
            f'{BASE_URL}/login',
            json=NONEXISTENT_USER,
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        data = response.json()
        assert 'user' not in data


class TestLoginMissingFields:
    """Test login with missing required fields."""

    def test_login_missing_password_returns_400(self):
        """Test 4a: Missing password field returns 400."""
        response = requests.post(
            f'{BASE_URL}/login',
            json={'email': VALID_USER['email']},
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        assert response.status_code == 400
        data = response.json()
        assert 'error' in data

    def test_login_missing_email_returns_400(self):
        """Test 4b: Missing email field returns 400."""
        response = requests.post(
            f'{BASE_URL}/login',
            json={'password': VALID_USER['password']},
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        assert response.status_code == 400
        data = response.json()
        assert 'error' in data

    def test_login_both_fields_missing_returns_400(self):
        """Test 4c: Both fields missing returns 400."""
        response = requests.post(
            f'{BASE_URL}/login',
            json={},
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        assert response.status_code == 400
        data = response.json()
        assert 'error' in data

    def test_login_missing_fields_error_message(self):
        """Verify error message for missing credentials."""
        response = requests.post(
            f'{BASE_URL}/login',
            json={},
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        data = response.json()
        assert 'required' in data['error'].lower()


class TestLoginBlockedUser:
    """Test login with blocked user account."""

    def test_login_blocked_user_returns_403(self):
        """Test login attempt with blocked user account."""
        response = requests.post(
            f'{BASE_URL}/login',
            json=BLOCKED_USER,
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        assert response.status_code == 403
        data = response.json()
        assert 'error' in data

    def test_login_blocked_user_specific_error(self):
        """Verify specific error message for blocked user."""
        response = requests.post(
            f'{BASE_URL}/login',
            json=BLOCKED_USER,
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        data = response.json()
        assert 'blocked' in data['error'].lower()


class TestLoginInvalidData:
    """Test 5: Invalid request data handling."""

    def test_login_with_empty_email(self):
        """Test login with empty email string."""
        response = requests.post(
            f'{BASE_URL}/login',
            json={
                'email': '',
                'password': VALID_USER['password']
            },
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        # Empty email should be treated as missing
        assert response.status_code == 400

    def test_login_with_empty_password(self):
        """Test login with empty password string."""
        response = requests.post(
            f'{BASE_URL}/login',
            json={
                'email': VALID_USER['email'],
                'password': ''
            },
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        # Empty password should be treated as missing
        assert response.status_code == 400

    def test_login_with_null_email(self):
        """Test login with null email value."""
        response = requests.post(
            f'{BASE_URL}/login',
            json={
                'email': None,
                'password': VALID_USER['password']
            },
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        assert response.status_code == 400

    def test_login_with_null_password(self):
        """Test login with null password value."""
        response = requests.post(
            f'{BASE_URL}/login',
            json={
                'email': VALID_USER['email'],
                'password': None
            },
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        assert response.status_code == 400

    def test_login_with_integer_email(self):
        """Test login with integer in email field."""
        response = requests.post(
            f'{BASE_URL}/login',
            json={
                'email': 12345,
                'password': VALID_USER['password']
            },
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        # Should either reject or attempt comparison
        assert response.status_code in [400, 401]


class TestHTTPMethodValidation:
    """Test 6: HTTP method validation."""

    def test_login_get_method_not_supported(self):
        """Test that GET method is not supported on /login endpoint."""
        response = requests.get(
            f'{BASE_URL}/login',
            timeout=REQUEST_TIMEOUT
        )
        # Should return 405 Method Not Allowed or 404 Not Found
        assert response.status_code in [404, 405]

    def test_login_put_method_not_supported(self):
        """Test that PUT method is not supported on /login endpoint."""
        response = requests.put(
            f'{BASE_URL}/login',
            json=VALID_USER,
            timeout=REQUEST_TIMEOUT
        )
        assert response.status_code in [404, 405]

    def test_login_delete_method_not_supported(self):
        """Test that DELETE method is not supported on /login endpoint."""
        response = requests.delete(
            f'{BASE_URL}/login',
            timeout=REQUEST_TIMEOUT
        )
        assert response.status_code in [404, 405]


class TestContentTypeHandling:
    """Test content type handling."""

    def test_login_post_with_correct_content_type(self):
        """Test POST with correct Content-Type header."""
        response = requests.post(
            f'{BASE_URL}/login',
            json=VALID_USER,
            timeout=REQUEST_TIMEOUT,
            headers={'Content-Type': 'application/json'}
        )
        assert response.status_code == 200

    def test_login_post_without_explicit_content_type(self):
        """Test POST with requests default Content-Type."""
        response = requests.post(
            f'{BASE_URL}/login',
            json=VALID_USER,
            timeout=REQUEST_TIMEOUT
        )
        # Should still work; requests sets Content-Type: application/json
        assert response.status_code == 200


if __name__ == '__main__':
    # Allow running: python test_auth.py
    pytest.main([__file__, '-v', '--tb=short'])
