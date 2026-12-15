from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from django.db.models import Avg, Count
from profiles_app.models import Profile
from offers_app.models import Offer
from reviews_app.models import Review


class BaseInfoView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        review_count = Review.objects.count()
        average_rating = self.get_average_rating()
        business_profile_count = Profile.objects.filter(type='business').count()
        offer_count = Offer.objects.count()
        return Response({
            'review_count': review_count,
            'average_rating': average_rating,
            'business_profile_count': business_profile_count,
            'offer_count': offer_count,
        })

    def get_average_rating(self):
        result = Review.objects.aggregate(avg=Avg('rating'))['avg']
        return round(result, 1) if result is not None else 0