"""API views for offers and offer details."""

from django.db.models import Min
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated

from offers_app.models import Offer, OfferDetail

from .pagination import OfferPagination
from .permissions import IsBusinessUser, IsOfferOwner
from .serializers import (
    OfferDetailReadSerializer,
    OfferDetailSerializer,
    OfferListSerializer,
    OfferWriteSerializer,
)


class OfferViewSet(viewsets.ModelViewSet):
    """ViewSet for listing, creating and updating offers."""

    queryset = Offer.objects.all()
    serializer_class = OfferListSerializer
    pagination_class = OfferPagination
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    search_fields = ['title', 'description']
    ordering_fields = ['updated_at', 'min_price']
    ordering = ['-updated_at']

    def get_queryset(self):
        """Return the annotated and filtered offer queryset."""
        queryset = self.annotate_queryset(Offer.objects.all())
        queryset = self.filter_creator(queryset)
        queryset = self.filter_min_price(queryset)
        return self.filter_max_delivery(queryset)

    def annotate_queryset(self, queryset):
        """Annotate minimum price and minimum delivery time."""
        return queryset.annotate(
            min_price=Min('details__price'),
            min_delivery_time=Min('details__delivery_time_in_days')
        )

    def filter_creator(self, queryset):
        """Filter offers by the creator_id query parameter."""
        creator_id = self.request.query_params.get('creator_id')
        if creator_id:
            return queryset.filter(user_id=creator_id)
        return queryset

    def filter_min_price(self, queryset):
        """Filter offers by the min_price query parameter."""
        min_price = self.request.query_params.get('min_price')
        if min_price:
            return queryset.filter(min_price__gte=min_price)
        return queryset

    def filter_max_delivery(self, queryset):
        """Filter offers by the max_delivery_time query parameter."""
        max_delivery = self.request.query_params.get('max_delivery_time')
        if max_delivery:
            return queryset.filter(min_delivery_time__lte=max_delivery)
        return queryset

    def get_serializer_class(self):
        """Return the serializer matching the current action."""
        if self.action == 'list':
            return OfferListSerializer
        if self.action == 'retrieve':
            return OfferDetailReadSerializer
        return OfferWriteSerializer

    def get_permissions(self):
        """Return permissions depending on the current action."""
        if self.action == 'list':
            return [AllowAny()]
        if self.action == 'create':
            return [IsAuthenticated(), IsBusinessUser()]
        if self.action in ['partial_update', 'destroy']:
            return [IsAuthenticated(), IsOfferOwner()]
        return [IsAuthenticated()]


class OfferDetailView(generics.RetrieveAPIView):
    """Retrieve a single offer detail package."""

    queryset = OfferDetail.objects.all()
    serializer_class = OfferDetailSerializer
    permission_classes = [IsAuthenticated]
