"""Tests for the reviews API endpoints."""

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from profiles_app.models import Profile
from reviews_app.models import Review


def _create_user(username, profile_type):
    """Create a user with a profile of the given type."""
    user = User.objects.create_user(username=username, password='pass')
    Profile.objects.create(user=user, type=profile_type)
    return user


class ReviewTestCase(APITestCase):
    """Test review list, filter, create, update and delete endpoints."""

    def setUp(self):
        """Create users and one sample review."""
        self.business_user = _create_user('business', 'business')
        self.customer_user = _create_user('customer', 'customer')
        self.other_customer = _create_user('other', 'customer')
        self.review = Review.objects.create(
            business_user=self.business_user,
            reviewer=self.customer_user,
            rating=4,
            description='Good'
        )

    def test_list_reviews_authenticated(self):
        """Authenticated user can list reviews."""
        self.client.force_authenticate(user=self.customer_user)
        response = self.client.get(reverse('review-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_list_reviews_business_user_can_read(self):
        """Any authenticated user, including business, can read reviews."""
        self.client.force_authenticate(user=self.business_user)
        response = self.client.get(reverse('review-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_list_reviews_unauthenticated(self):
        """Unauthenticated list request returns 401."""
        response = self.client.get(reverse('review-list'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_filter_reviews_by_business_user(self):
        """business_user_id filter returns matching reviews."""
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('review-list') + \
            f'?business_user_id={self.business_user.id}'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_filter_reviews_by_reviewer(self):
        """reviewer_id filter returns matching reviews."""
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('review-list') + f'?reviewer_id={self.customer_user.id}'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_ordering_reviews(self):
        """Reviews can be ordered by rating."""
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('review-list') + '?ordering=rating'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_review_customer(self):
        """Customer can create a review; reviewer is set automatically."""
        self.client.force_authenticate(user=self.other_customer)
        data = {'business_user': self.business_user.id,
                'rating': 5, 'description': 'Great'}
        response = self.client.post(
            reverse('review-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['reviewer'], self.other_customer.id)

    def test_create_review_business_forbidden(self):
        """Business user cannot create a review (403)."""
        self.client.force_authenticate(user=self.business_user)
        data = {'business_user': self.business_user.id,
                'rating': 5, 'description': 'Great'}
        response = self.client.post(
            reverse('review-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_review_unauthenticated(self):
        """Unauthenticated create returns 401."""
        data = {'business_user': self.business_user.id,
                'rating': 5, 'description': 'Great'}
        response = self.client.post(
            reverse('review-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_review_duplicate(self):
        """A second review for the same business user returns 400."""
        self.client.force_authenticate(user=self.customer_user)
        data = {'business_user': self.business_user.id,
                'rating': 5, 'description': 'Again'}
        response = self.client.post(
            reverse('review-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_review_owner(self):
        """Owner can update rating and description."""
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('review-detail', args=[self.review.id])
        data = {'rating': 5, 'description': 'Updated'}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['rating'], 5)
        self.assertEqual(response.data['description'], 'Updated')
        self.assertEqual(response.data['reviewer'], self.customer_user.id)
        self.assertEqual(response.data['business_user'], self.business_user.id)

    def test_patch_review_ignores_read_only_fields(self):
        """PATCH cannot change the business_user."""
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('review-detail', args=[self.review.id])
        response = self.client.patch(
            url, {'business_user': 999, 'rating': 5}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.review.refresh_from_db()
        self.assertEqual(self.review.business_user, self.business_user)

    def test_patch_review_non_owner(self):
        """Non-owner cannot patch the review (403)."""
        self.client.force_authenticate(user=self.other_customer)
        url = reverse('review-detail', args=[self.review.id])
        response = self.client.patch(url, {'rating': 1}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_patch_review_unauthenticated(self):
        """Unauthenticated patch returns 401."""
        url = reverse('review-detail', args=[self.review.id])
        response = self.client.patch(url, {'rating': 1}, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_patch_review_not_found(self):
        """Unknown review id on PATCH returns 404."""
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('review-detail', args=[999])
        response = self.client.patch(url, {'rating': 1}, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_review_owner(self):
        """Owner can delete the review."""
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('review-detail', args=[self.review.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Review.objects.count(), 0)

    def test_delete_review_non_owner(self):
        """Non-owner cannot delete the review (403)."""
        self.client.force_authenticate(user=self.other_customer)
        url = reverse('review-detail', args=[self.review.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_review_unauthenticated(self):
        """Unauthenticated delete returns 401."""
        url = reverse('review-detail', args=[self.review.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_delete_review_not_found(self):
        """Unknown review id on DELETE returns 404."""
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('review-detail', args=[999])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
