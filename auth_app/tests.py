"""Tests for the registration and login endpoints."""

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from profiles_app.models import Profile


class AuthTestCase(APITestCase):
    """Test registration and login behaviour."""

    def setUp(self):
        """Prepare URLs and a valid registration payload."""
        self.register_url = reverse('registration')
        self.login_url = reverse('login')
        self.user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'password123',
            'repeated_password': 'password123',
            'type': 'customer'
        }

    def test_registration_success(self):
        """Registration creates user, profile and token."""
        response = self.client.post(
            self.register_url, self.user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('token', response.data)
        self.assertEqual(response.data['username'], 'testuser')
        self.assertTrue(Profile.objects.filter(
            user__username='testuser').exists())

    def test_registration_password_mismatch(self):
        """Mismatching repeated password returns 400."""
        data = self.user_data.copy()
        data['repeated_password'] = 'wrong'
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_success(self):
        """Valid credentials return a token."""
        User.objects.create_user(username='testuser', password='password123')
        response = self.client.post(
            self.login_url,
            {'username': 'testuser', 'password': 'password123'},
            format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)

    def test_login_invalid(self):
        """Invalid credentials return 400."""
        response = self.client.post(
            self.login_url,
            {'username': 'nouser', 'password': 'wrong'},
            format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
