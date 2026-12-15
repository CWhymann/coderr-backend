from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from profiles_app.models import Profile


class ProfileTestCase(APITestCase):
    def setUp(self):
        self.customer_user = User.objects.create_user(username='customer', password='pass')
        self.business_user = User.objects.create_user(username='business', password='pass')
        self.other_user = User.objects.create_user(username='other', password='pass')
        self.customer_profile = Profile.objects.create(user=self.customer_user, type='customer')
        self.business_profile = Profile.objects.create(user=self.business_user, type='business')
        Profile.objects.create(user=self.other_user, type='customer')

    def test_get_profile_success(self):
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('profile-detail', args=[self.customer_user.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['first_name'], '')
        self.assertEqual(response.data['location'], '')

    def test_get_profile_unauthorized(self):
        url = reverse('profile-detail', args=[self.customer_user.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_profile_not_found(self):
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('profile-detail', args=[999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_patch_profile_owner(self):
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('profile-detail', args=[self.customer_user.id])
        data = {'first_name': 'Max', 'email': 'new@example.com'}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['first_name'], 'Max')
        self.customer_user.refresh_from_db()
        self.assertEqual(self.customer_user.email, 'new@example.com')

    def test_patch_profile_other_user(self):
        self.client.force_authenticate(user=self.other_user)
        url = reverse('profile-detail', args=[self.customer_user.id])
        response = self.client.patch(url, {'first_name': 'Max'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_get_business_profiles(self):
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('profiles-business')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['type'], 'business')

    def test_get_customer_profiles(self):
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('profiles-customer')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
        self.assertEqual(response.data[0]['type'], 'customer')
