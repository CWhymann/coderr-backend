from django.db.models import Min
from rest_framework import viewsets, filters, generics
from rest_framework.permissions import IsAuthenticated, AllowAny
from django_filters.rest_framework import DjangoFilterBackend

from offers_app.models import Offer, OfferDetail
from .serializers import (
    OfferListSerializer,
    OfferDetailReadSerializer,
    OfferWriteSerializer,
    OfferDetailSerializer,
)
from .permissions import IsBusinessUser, IsOfferOwner
from .pagination import OfferPagination


class OfferViewSet(viewsets.ModelViewSet):
    queryset = Offer.objects.all()
    serializer_class = OfferListSerializer
    pagination_class = OfferPagination
    filter_backends = [DjangoFilterBackend,
                       filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'description']
    ordering_fields = ['updated_at', 'min_price']
    ordering = ['-updated_at']

    def get_queryset(self):
        queryset = self.annotate_queryset(Offer.objects.all())
        queryset = self.filter_creator(queryset)
        queryset = self.filter_min_price(queryset)
        return self.filter_max_delivery(queryset)

    def annotate_queryset(self, queryset):
        return queryset.annotate(
            min_price=Min('details__price'),
            min_delivery_time=Min('details__delivery_time_in_days')
        )

    def filter_creator(self, queryset):
        creator_id = self.request.query_params.get('creator_id')
        return queryset.filter(user_id=creator_id) if creator_id else queryset

    def filter_min_price(self, queryset):
        min_price = self.request.query_params.get('min_price')
        return queryset.filter(min_price__gte=min_price) if min_price else queryset

    def filter_max_delivery(self, queryset):
        max_delivery = self.request.query_params.get('max_delivery_time')
        return queryset.filter(min_delivery_time__lte=max_delivery) if max_delivery else queryset

    def get_serializer_class(self):
        if self.action == 'list':
            return OfferListSerializer
        if self.action == 'retrieve':
            return OfferDetailReadSerializer
        return OfferWriteSerializer

    def get_permissions(self):
        if self.action == 'list':
            return [AllowAny()]
        if self.action == 'create':
            return [IsAuthenticated(), IsBusinessUser()]
        if self.action in ['partial_update', 'destroy']:
            return [IsAuthenticated(), IsOfferOwner()]
        return [IsAuthenticated()]


class OfferDetailView(generics.RetrieveAPIView):
    queryset = OfferDetail.objects.all()
    serializer_class = OfferDetailSerializer
    permission_classes = [IsAuthenticated]
