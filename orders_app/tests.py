"""Tests for the orders API endpoints."""

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from offers_app.models import Offer, OfferDetail
from orders_app.models import Order
from profiles_app.models import Profile


def _create_user(username, profile_type):
    """Create a user with a profile of the given type."""
    user = User.objects.create_user(username=username, password='pass')
    Profile.objects.create(user=user, type=profile_type)
    return user


def _create_order(customer, business):
    """Create a sample order between customer and business."""
    return Order.objects.create(
        customer_user=customer,
        business_user=business,
        title='Basic',
        revisions=1,
        delivery_time_in_days=5,
        price=100,
        features=['a'],
        offer_type='basic',
        status='in_progress',
    )


class OrderTestCase(APITestCase):
    """Test order list, create, update and count endpoints."""

    def setUp(self):
        """Create users, an offer detail and a sample order."""
        self.business_user = _create_user('business', 'business')
        self.other_business = _create_user('other', 'business')
        self.customer_user = _create_user('customer', 'customer')
        self.offer = Offer.objects.create(
            user=self.business_user, title='Offer', description='Desc')
        self.detail = OfferDetail.objects.create(
            offer=self.offer, title='Basic', revisions=1,
            delivery_time_in_days=5, price=100, features=['a'],
            offer_type='basic')
        self.order = _create_order(self.customer_user, self.business_user)

    def test_list_orders_customer(self):
        """Customer sees their own orders."""
        self.client.force_authenticate(user=self.customer_user)
        response = self.client.get(reverse('order-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_list_orders_business(self):
        """Business user sees orders where they are the business."""
        self.client.force_authenticate(user=self.business_user)
        response = self.client.get(reverse('order-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_list_orders_other_business_empty(self):
        """Unrelated business user sees no orders."""
        self.client.force_authenticate(user=self.other_business)
        response = self.client.get(reverse('order-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_list_orders_unauthenticated(self):
        """Unauthenticated list request returns 401."""
        response = self.client.get(reverse('order-list'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_order_customer(self):
        """Customer can create an order from an offer detail."""
        self.client.force_authenticate(user=self.customer_user)
        response = self.client.post(
            reverse('order-list'), {'offer_detail_id': self.detail.id},
            format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['status'], 'in_progress')
        self.assertEqual(Order.objects.count(), 2)
        self._assert_order_copied_from_detail(
            Order.objects.latest('created_at'))

    def test_create_order_business_forbidden(self):
        """Business user cannot create an order (403)."""
        self.client.force_authenticate(user=self.business_user)
        response = self.client.post(
            reverse('order-list'), {'offer_detail_id': self.detail.id},
            format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_order_invalid_detail(self):
        """Unknown offer detail id returns 400."""
        self.client.force_authenticate(user=self.customer_user)
        response = self.client.post(
            reverse('order-list'), {'offer_detail_id': 999},
            format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_order_status_business(self):
        """Business user can update the order status."""
        self.client.force_authenticate(user=self.business_user)
        url = reverse('order-detail', args=[self.order.id])
        response = self.client.patch(
            url, {'status': 'completed'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'completed')

    def test_patch_order_status_other_business_forbidden(self):
        """Other business user cannot update the order (403)."""
        self.client.force_authenticate(user=self.other_business)
        url = reverse('order-detail', args=[self.order.id])
        response = self.client.patch(
            url, {'status': 'completed'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_patch_order_status_customer_forbidden(self):
        """Customer cannot update the order status (403)."""
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('order-detail', args=[self.order.id])
        response = self.client.patch(
            url, {'status': 'completed'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_order_count(self):
        """Business user order count returns in-progress orders."""
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('order-count', args=[self.business_user.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['order_count'], 1)

    def test_order_count_no_business(self):
        """Order count for non-business user returns 404."""
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('order-count', args=[self.customer_user.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_completed_order_count(self):
        """Completed order count returns completed orders."""
        self.order.status = 'completed'
        self.order.save()
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('completed-order-count', args=[self.business_user.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['completed_order_count'], 1)

    def test_completed_order_count_no_business(self):
        """Completed count for non-business user returns 404."""
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('completed-order-count', args=[self.customer_user.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def _assert_order_copied_from_detail(self, order):
        """Assert that the order copied all fields from the detail."""
        self.assertEqual(order.customer_user, self.customer_user)
        self.assertEqual(order.business_user, self.business_user)
        self.assertEqual(order.title, self.detail.title)
        self.assertEqual(order.revisions, self.detail.revisions)
        self.assertEqual(order.delivery_time_in_days,
                         self.detail.delivery_time_in_days)
        self.assertEqual(order.price, self.detail.price)
        self.assertEqual(order.features, self.detail.features)
        self.assertEqual(order.offer_type, self.detail.offer_type)
