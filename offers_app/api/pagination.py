"""Pagination settings for the offers API."""

from rest_framework.pagination import PageNumberPagination


class OfferPagination(PageNumberPagination):
    """Page number pagination with a configurable page size."""

    page_size = 6
    page_size_query_param = 'page_size'
    max_page_size = 100
