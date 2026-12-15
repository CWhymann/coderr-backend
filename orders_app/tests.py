from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from profiles_app.models import Profile
from offers_app.models import Offer, OfferDetail
from orders_app.models import Order


class OrderTestCase(APITestCase):
    def setUp(self):
        self.business_user = User.objects.create_user(username='business', password='pass')
        self.other_business = User.objects.create_user(username='other', password='pass')
        self.customer_user = User.objects.create_user(username='customer', password='pass')
        Profile.objects.create(user=self.business_user, type='business')
        Profile.objects.create(user=self.other_business, type='business')
        Profile.objects.create(user=self.customer_user, type='customer')
        self.offer = Offer.objects.create(user=self.business_user, title='Offer', description='Desc')
        self.detail = OfferDetail.objects.create(
            offer=self.offer, title='Basic', revisions=1, delivery_time_in_days=5,
            price=100, features=['a'], offer_type='basic'
        )
        self.order = Order.objects.create(
            customer_user=self.customer_user, business_user=self.business_user,
            title='Basic', revisions=1, delivery_time_in_days=5, price=100,
            features=['a'], offer_type='basic', status='in_progress'
        )

    def test_list_orders_customer(self):
        self.client.force_authenticate(user=self.customer_user)
        response = self.client.get(reverse('order-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_list_orders_business(self):
        self.client.force_authenticate(user=self.business_user)
        response = self.client.get(reverse('order-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_list_orders_other_business_empty(self):
        self.client.force_authenticate(user=self.other_business)
        response = self.client.get(reverse('order-list'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_list_orders_unauthenticated(self):
        response = self.client.get(reverse('order-list'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_order_customer(self):
        self.client.force_authenticate(user=self.customer_user)
        response = self.client.post(reverse('order-list'), {'offer_detail_id': self.detail.id}, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['status'], 'in_progress')
        self.assertEqual(Order.objects.count(), 2)

    def test_create_order_business_forbidden(self):
        self.client.force_authenticate(user=self.business_user)
        response = self.client.post(reverse('order-list'), {'offer_detail_id': self.detail.id}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_order_invalid_detail(self):
        self.client.force_authenticate(user=self.customer_user)
        response = self.client.post(reverse('order-list'), {'offer_detail_id': 999}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_order_status_business(self):
        self.client.force_authenticate(user=self.business_user)
        url = reverse('order-detail', args=[self.order.id])
        response = self.client.patch(url, {'status': 'completed'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'completed')

    def test_patch_order_status_other_business_forbidden(self):
        self.client.force_authenticate(user=self.other_business)
        url = reverse('order-detail', args=[self.order.id])
        response = self.client.patch(url, {'status': 'completed'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_patch_order_status_customer_forbidden(self):
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('order-detail', args=[self.order.id])
        response = self.client.patch(url, {'status': 'completed'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_order_count(self):
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('order-count', args=[self.business_user.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['order_count'], 1)

    def test_order_count_no_business(self):
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('order-count', args=[self.customer_user.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_completed_order_count(self):
        self.order.status = 'completed'
        self.order.save()
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('completed-order-count', args=[self.business_user.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['completed_order_count'], 1)

    def test_completed_order_count_no_business(self):
        self.client.force_authenticate(user=self.customer_user)
        url = reverse('completed-order-count', args=[self.customer_user.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
