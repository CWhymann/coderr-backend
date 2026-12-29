from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from profiles_app.models import Profile
from offers_app.models import Offer, OfferDetail


def _offer_payload():
    return {
        'title': 'New Offer',
        'description': 'Desc',
        'details': [
            {'title': 'Basic', 'revisions': 1, 'delivery_time_in_days': 5,
                'price': 100, 'features': ['a'], 'offer_type': 'basic'},
            {'title': 'Standard', 'revisions': 2, 'delivery_time_in_days': 7,
                'price': 200, 'features': ['b'], 'offer_type': 'standard'},
            {'title': 'Premium', 'revisions': 3, 'delivery_time_in_days': 10,
                'price': 500, 'features': ['c'], 'offer_type': 'premium'},
        ],
    }


class OfferTestCase(APITestCase):
    def setUp(self):
        self.business_user = User.objects.create_user(
            username='business', password='pass')
        self.customer_user = User.objects.create_user(
            username='customer', password='pass')
        self.other_business = User.objects.create_user(
            username='other', password='pass')
        Profile.objects.create(user=self.business_user, type='business')
        Profile.objects.create(user=self.customer_user, type='customer')
        Profile.objects.create(user=self.other_business, type='business')
        self.offer, self.details = self.create_offer(self.business_user)

    def create_offer(self, user, title='Test Offer'):
        offer = Offer.objects.create(
            user=user, title=title, description='Description')
        details = [
            OfferDetail.objects.create(offer=offer, title='Basic', revisions=1,
                                       delivery_time_in_days=5, price=100, features=['a'], offer_type='basic'),
            OfferDetail.objects.create(offer=offer, title='Standard', revisions=2,
                                       delivery_time_in_days=7, price=200, features=['b'], offer_type='standard'),
            OfferDetail.objects.create(offer=offer, title='Premium', revisions=3,
                                       delivery_time_in_days=10, price=500, features=['c'], offer_type='premium'),
        ]
        return offer, details

    def test_list_offers(self):
        response = self.client.get(reverse('offer-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        offer_data = response.data['results'][0]
        self.assertEqual(offer_data['min_price'], 100)
        self.assertEqual(offer_data['min_delivery_time'], 5)
        self.assertIn('user_details', offer_data)
        self.assertIn('details', offer_data)

    def test_filter_offers_by_creator(self):
        self.create_offer(self.other_business, 'Other Offer')
        url = reverse('offer-list') + f'?creator_id={self.other_business.id}'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results']
                         [0]['user'], self.other_business.id)

    def test_filter_offers_by_min_price(self):
        url = reverse('offer-list') + '?min_price=150'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 0)

    def test_filter_offers_by_max_delivery_time(self):
        url = reverse('offer-list') + '?max_delivery_time=5'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_search_offers(self):
        url = reverse('offer-list') + '?search=Test'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_ordering_offers(self):
        url = reverse('offer-list') + '?ordering=-min_price'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_retrieve_offer(self):
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('offer-detail', args=[self.offer.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertNotIn('user_details', response.data)

    def test_retrieve_offer_not_found(self):
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('offer-detail', args=[999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_create_offer_business(self):
        self.client.force_authenticate(user=self.business_user)
        data = _offer_payload()
        response = self.client.post(reverse('offer-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Offer.objects.count(), 2)

    def test_create_offer_customer(self):
        self.client.force_authenticate(user=self.customer_user)
        response = self.client.post(reverse('offer-list'), {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_offer_unauthenticated(self):
        response = self.client.post(reverse('offer-list'), {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_offer_invalid_details(self):
        self.client.force_authenticate(user=self.business_user)
        data = {'title': 'New', 'description': 'Desc', 'details': [
            {'title': 'One', 'revisions': 1, 'delivery_time_in_days': 5, 'price': 100, 'features': ['a'], 'offer_type': 'basic'}]}
        response = self.client.post(reverse('offer-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_offer_owner(self):
        self.client.force_authenticate(user=self.business_user)
        url = reverse('offer-detail', args=[self.offer.id])
        data = {'title': 'Updated Title'}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Updated Title')

    def test_patch_offer_non_owner(self):
        self.client.force_authenticate(user=self.other_business)
        url = reverse('offer-detail', args=[self.offer.id])
        response = self.client.patch(url, {'title': 'X'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_offer_owner(self):
        self.client.force_authenticate(user=self.business_user)
        url = reverse('offer-detail', args=[self.offer.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Offer.objects.count(), 0)

    def test_delete_offer_non_owner(self):
        self.client.force_authenticate(user=self.other_business)
        url = reverse('offer-detail', args=[self.offer.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_offerdetail_authenticated(self):
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('offerdetail-detail', args=[self.details[0].id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Basic')

    def test_offerdetail_unauthenticated(self):
        url = reverse('offerdetail-detail', args=[self.details[0].id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_offerdetail_not_found(self):
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('offerdetail-detail', args=[999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)