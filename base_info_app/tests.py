from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from profiles_app.models import Profile
from offers_app.models import Offer
from reviews_app.models import Review


class BaseInfoTestCase(APITestCase):
    def setUp(self):
        self.url = reverse('base-info')

    def create_user_with_profile(self, username, user_type):
        user = User.objects.create_user(username=username, password='pass')
        Profile.objects.create(user=user, type=user_type)
        return user

    def test_base_info_empty(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['review_count'], 0)
        self.assertEqual(response.data['average_rating'], 0)
        self.assertEqual(response.data['business_profile_count'], 0)
        self.assertEqual(response.data['offer_count'], 0)

    def test_base_info_business_profiles(self):
        self.create_user_with_profile('b1', 'business')
        self.create_user_with_profile('b2', 'business')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['business_profile_count'], 2)

    def test_base_info_offers(self):
        business = self.create_user_with_profile('b1', 'business')
        Offer.objects.create(user=business, title='O1', description='D1')
        Offer.objects.create(user=business, title='O2', description='D2')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['offer_count'], 2)

    def test_base_info_reviews_and_average(self):
        business = self.create_user_with_profile('b1', 'business')
        customer = self.create_user_with_profile('c1', 'customer')
        Review.objects.create(business_user=business, reviewer=customer, rating=4, description='R1')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['review_count'], 1)
        self.assertEqual(response.data['average_rating'], 4.0)

    def test_base_info_average_rounding(self):
        business = self.create_user_with_profile('b1', 'business')
        c1 = self.create_user_with_profile('c1', 'customer')
        c2 = self.create_user_with_profile('c2', 'customer')
        Review.objects.create(business_user=business, reviewer=c1, rating=4, description='R1')
        Review.objects.create(business_user=business, reviewer=c2, rating=5, description='R2')
        response = self.client.get(self.url)
        self.assertEqual(response.data['average_rating'], 4.5)
