"""Tests for the offers API endpoints."""

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from offers_app.models import Offer, OfferDetail
from profiles_app.models import Profile


def _offer_payload():
    """Return a valid payload with three unique detail types."""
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


def _create_detail(offer, title, offer_type, price, delivery_time, revisions):
    """Create one offer detail package."""
    return OfferDetail.objects.create(
        offer=offer, title=title, revisions=revisions,
        delivery_time_in_days=delivery_time, price=price,
        features=['a'], offer_type=offer_type)


class OfferTestCase(APITestCase):
    """Test offer list, detail, create, update and delete endpoints."""

    def setUp(self):
        """Create users, profiles and a sample offer with details."""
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
        """Create an offer with basic, standard and premium details."""
        offer = Offer.objects.create(
            user=user, title=title, description='Description')
        details = [
            _create_detail(offer, 'Basic', 'basic', 100, 5, 1),
            _create_detail(offer, 'Standard', 'standard', 200, 7, 2),
            _create_detail(offer, 'Premium', 'premium', 500, 10, 3),
        ]
        return offer, details

    def test_list_offers(self):
        """List endpoint returns paginated offers with metadata."""
        response = self.client.get(reverse('offer-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        offer_data = response.data['results'][0]
        self.assertEqual(offer_data['min_price'], 100)
        self.assertEqual(offer_data['min_delivery_time'], 5)
        self.assertIn('user_details', offer_data)
        self.assertIn('details', offer_data)

    def test_filter_offers_by_creator(self):
        """creator_id filter returns only offers by that user."""
        self.create_offer(self.other_business, 'Other Offer')
        url = reverse('offer-list') + f'?creator_id={self.other_business.id}'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results']
                         [0]['user'], self.other_business.id)

    def test_filter_offers_by_min_price(self):
        """min_price filter excludes cheaper offers."""
        url = reverse('offer-list') + '?min_price=150'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 0)

    def test_filter_offers_by_max_delivery_time(self):
        """max_delivery_time filter keeps offers within the limit."""
        url = reverse('offer-list') + '?max_delivery_time=5'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_search_offers(self):
        """search filters on title and description."""
        url = reverse('offer-list') + '?search=Test'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_ordering_offers(self):
        """ordering parameter sorts offers by min_price."""
        url = reverse('offer-list') + '?ordering=-min_price'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_retrieve_offer(self):
        """Authenticated detail response omits user_details."""
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('offer-detail', args=[self.offer.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertNotIn('user_details', response.data)

    def test_retrieve_offer_not_found(self):
        """Unknown offer id returns 404."""
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('offer-detail', args=[999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_create_offer_business(self):
        """Business user can create an offer with three details."""
        self.client.force_authenticate(user=self.business_user)
        data = _offer_payload()
        response = self.client.post(reverse('offer-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Offer.objects.count(), 2)

    def test_create_offer_customer(self):
        """Customer cannot create an offer (403)."""
        self.client.force_authenticate(user=self.customer_user)
        response = self.client.post(reverse('offer-list'), {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_offer_unauthenticated(self):
        """Unauthenticated create returns 401."""
        response = self.client.post(reverse('offer-list'), {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_offer_invalid_details(self):
        """Offer with fewer than three details returns 400."""
        self.client.force_authenticate(user=self.business_user)
        detail = {'title': 'One', 'revisions': 1,
                  'delivery_time_in_days': 5, 'price': 100,
                  'features': ['a'], 'offer_type': 'basic'}
        data = {'title': 'New', 'description': 'Desc',
                'details': [detail]}
        response = self.client.post(reverse('offer-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_offer_duplicate_detail_type(self):
        """Create with duplicate offer_type values returns 400."""
        self.client.force_authenticate(user=self.business_user)
        data = _offer_payload()
        data['details'][1]['offer_type'] = 'basic'
        response = self.client.post(reverse('offer-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_offer_owner(self):
        """Owner can update the offer title."""
        self.client.force_authenticate(user=self.business_user)
        url = reverse('offer-detail', args=[self.offer.id])
        data = {'title': 'Updated Title'}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Updated Title')

    def test_patch_offer_non_owner(self):
        """Non-owner cannot patch the offer."""
        self.client.force_authenticate(user=self.other_business)
        url = reverse('offer-detail', args=[self.offer.id])
        response = self.client.patch(url, {'title': 'X'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_patch_offer_detail_by_offer_type(self):
        """PATCH updates the detail selected by offer_type."""
        self.client.force_authenticate(user=self.business_user)
        url = reverse('offer-detail', args=[self.offer.id])
        data = {'details': [{'offer_type': 'basic', 'price': 150}]}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        basic_id = self.details[0].id
        basic = OfferDetail.objects.get(id=basic_id)
        other = OfferDetail.objects.get(id=self.details[1].id)
        self.assertEqual(basic.price, 150)
        self.assertEqual(other.price, 200)
        self.assertEqual(OfferDetail.objects.count(), 3)
        self.assertEqual(basic.id, basic_id)

    def test_patch_offer_detail_missing_offer_type(self):
        """PATCH detail without offer_type returns 400."""
        self.client.force_authenticate(user=self.business_user)
        url = reverse('offer-detail', args=[self.offer.id])
        data = {'details': [{'price': 150}]}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_offer_duplicate_detail_type(self):
        """PATCH with duplicate offer_type values returns 400."""
        self.client.force_authenticate(user=self.business_user)
        url = reverse('offer-detail', args=[self.offer.id])
        data = {'details': [
            {'offer_type': 'basic', 'price': 150},
            {'offer_type': 'basic', 'price': 160}]}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_offer_unknown_detail_type(self):
        """PATCH with an unknown offer_type returns 400."""
        self.client.force_authenticate(user=self.business_user)
        url = reverse('offer-detail', args=[self.offer.id])
        data = {'details': [{'offer_type': 'gold', 'price': 150}]}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_offer_empty_details(self):
        """PATCH with an empty details list changes nothing."""
        self.client.force_authenticate(user=self.business_user)
        url = reverse('offer-detail', args=[self.offer.id])
        original = list(
            OfferDetail.objects.filter(offer=self.offer).values(
                'id', 'price', 'title', 'offer_type'))
        response = self.client.patch(
            url, {'details': []}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        current = list(
            OfferDetail.objects.filter(offer=self.offer).values(
                'id', 'price', 'title', 'offer_type'))
        self.assertEqual(current, original)

    def test_delete_offer_owner(self):
        """Owner can delete the offer."""
        self.client.force_authenticate(user=self.business_user)
        url = reverse('offer-detail', args=[self.offer.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Offer.objects.count(), 0)

    def test_delete_offer_non_owner(self):
        """Non-owner cannot delete the offer."""
        self.client.force_authenticate(user=self.other_business)
        url = reverse('offer-detail', args=[self.offer.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_offerdetail_authenticated(self):
        """Authenticated user can read an offer detail."""
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('offerdetail-detail', args=[self.details[0].id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Basic')

    def test_offerdetail_unauthenticated(self):
        """Unauthenticated offer detail request returns 401."""
        url = reverse('offerdetail-detail', args=[self.details[0].id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_offerdetail_not_found(self):
        """Unknown offer detail id returns 404."""
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('offerdetail-detail', args=[999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
