from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from profiles_app.models import Profile
from reviews_app.models import Review


class ReviewTestCase(APITestCase):
    def setUp(self):
        self.business_user = User.objects.create_user(username='business', password='pass')
        self.customer_user = User.objects.create_user(username='customer', password='pass')
        self.other_customer = User.objects.create_user(username='other', password='pass')
        Profile.objects.create(user=self.business_user, type='business')
        Profile.objects.create(user=self.customer_user, type='customer')
        Profile.objects.create(user=self.other_customer, type='customer')
        self.review = Review.objects.create(
            business_user=self.business_user,
            reviewer=self.customer_user,
            rating=4,
            description='Good'
        )

    def test_list_reviews_authenticated(self):
        self.client.force_authenticate(user=self.customer_user)
        response = self.client.get(reverse('review-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_list_reviews_unauthenticated(self):
        response = self.client.get(reverse('review-list'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_filter_reviews_by_business_user(self):
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('review-list') + f'?business_user_id={self.business_user.id}'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_filter_reviews_by_reviewer(self):
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('review-list') + f'?reviewer_id={self.customer_user.id}'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_ordering_reviews(self):
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('review-list') + '?ordering=rating'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_review_customer(self):
        self.client.force_authenticate(user=self.other_customer)
        data = {'business_user': self.business_user.id, 'rating': 5, 'description': 'Great'}
        response = self.client.post(reverse('review-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['reviewer'], self.other_customer.id)

    def test_create_review_business_forbidden(self):
        self.client.force_authenticate(user=self.business_user)
        data = {'business_user': self.business_user.id, 'rating': 5, 'description': 'Great'}
        response = self.client.post(reverse('review-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_review_duplicate(self):
        self.client.force_authenticate(user=self.customer_user)
        data = {'business_user': self.business_user.id, 'rating': 5, 'description': 'Again'}
        response = self.client.post(reverse('review-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_review_owner(self):
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('review-detail', args=[self.review.id])
        data = {'rating': 5, 'description': 'Updated'}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['rating'], 5)

    def test_patch_review_non_owner(self):
        self.client.force_authenticate(user=self.other_customer)
        url = reverse('review-detail', args=[self.review.id])
        response = self.client.patch(url, {'rating': 1}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_review_owner(self):
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('review-detail', args=[self.review.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Review.objects.count(), 0)

    def test_delete_review_non_owner(self):
        self.client.force_authenticate(user=self.other_customer)
        url = reverse('review-detail', args=[self.review.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
