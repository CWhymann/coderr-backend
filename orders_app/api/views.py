"""API views for orders."""

from django.contrib.auth.models import User
from django.db.models import Q
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from orders_app.models import Order

from .permissions import (
    IsBusinessUser,
    IsCustomerUser,
    IsOrderBusinessUser,
)
from .serializers import (
    OrderCreateSerializer,
    OrderSerializer,
    OrderUpdateSerializer,
)


class OrderListCreateView(generics.ListCreateAPIView):
    """List the user's orders and allow customers to create orders."""

    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Return orders where the user is customer or business."""
        user = self.request.user
        return Order.objects.filter(
            Q(customer_user=user) | Q(business_user=user))

    def get_serializer_class(self):
        """Use the create serializer for POST requests."""
        if self.request.method == 'POST':
            return OrderCreateSerializer
        return OrderSerializer

    def get_permissions(self):
        """Require a customer profile for creating orders."""
        if self.request.method == 'POST':
            return [IsAuthenticated(), IsCustomerUser()]
        return [IsAuthenticated()]

    def create(self, request, *args, **kwargs):
        """Create an order and return it with status 201."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        return Response(
            OrderSerializer(order).data,
            status=status.HTTP_201_CREATED)


class OrderUpdateView(generics.UpdateAPIView):
    """Allow a business user to update the status of their order."""

    queryset = Order.objects.all()
    serializer_class = OrderUpdateSerializer
    permission_classes = [
        IsAuthenticated,
        IsBusinessUser,
        IsOrderBusinessUser,
    ]
    http_method_names = ['patch']

    def partial_update(self, request, *args, **kwargs):
        """Partially update the order status."""
        instance = self.get_object()
        serializer = self.get_serializer(
            instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        return Response(
            OrderSerializer(order).data,
            status=status.HTTP_200_OK)


class OrderCountView(APIView):
    """Return the count of in-progress orders for a business user."""

    permission_classes = [IsAuthenticated]

    def get(self, request, business_user_id):
        """Return the in-progress order count or 404."""
        business_user_exists = User.objects.filter(
            id=business_user_id, profile__type='business').exists()
        if not business_user_exists:
            return Response(
                {'detail': 'Business user not found.'},
                status=status.HTTP_404_NOT_FOUND)
        order_count = Order.objects.filter(
            business_user_id=business_user_id,
            status='in_progress').count()
        return Response({'order_count': order_count})


class CompletedOrderCountView(APIView):
    """Return the count of completed orders for a business user."""

    permission_classes = [IsAuthenticated]

    def get(self, request, business_user_id):
        """Return the completed order count or 404."""
        business_user_exists = User.objects.filter(
            id=business_user_id, profile__type='business').exists()
        if not business_user_exists:
            return Response(
                {'detail': 'Business user not found.'},
                status=status.HTTP_404_NOT_FOUND)
        completed_order_count = Order.objects.filter(
            business_user_id=business_user_id,
            status='completed').count()
        return Response(
            {'completed_order_count': completed_order_count})
