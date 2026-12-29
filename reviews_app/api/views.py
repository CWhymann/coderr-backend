"""API views for business reviews."""

from rest_framework import filters, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from reviews_app.models import Review

from .permissions import IsCustomer, IsReviewOwner
from .serializers import ReviewSerializer, ReviewUpdateSerializer


class ReviewViewSet(viewsets.ModelViewSet):
    """ViewSet for listing, creating, updating and deleting reviews."""

    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['updated_at', 'rating']
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_queryset(self):
        """Return reviews filtered by business_user_id or reviewer_id."""
        queryset = Review.objects.all()
        business_user_id = self.request.query_params.get('business_user_id')
        reviewer_id = self.request.query_params.get('reviewer_id')
        if business_user_id:
            queryset = queryset.filter(business_user_id=business_user_id)
        if reviewer_id:
            queryset = queryset.filter(reviewer_id=reviewer_id)
        return queryset

    def get_serializer_class(self):
        """Use the update serializer for PATCH requests."""
        if self.action == 'partial_update':
            return ReviewUpdateSerializer
        return ReviewSerializer

    def get_permissions(self):
        """Require customer or owner permissions per action."""
        if self.action == 'create':
            return [IsAuthenticated(), IsCustomer()]
        if self.action in ['partial_update', 'destroy']:
            return [IsAuthenticated(), IsReviewOwner()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        """Set the request user as the review's reviewer."""
        serializer.save(reviewer=self.request.user)

    def partial_update(self, request, *args, **kwargs):
        """Partially update a review's rating and description."""
        instance = self.get_object()
        serializer = self.get_serializer(
            instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        review = serializer.save()
        return Response(
            ReviewSerializer(review).data,
            status=status.HTTP_200_OK)
