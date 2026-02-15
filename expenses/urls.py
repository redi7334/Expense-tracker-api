from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    CategoryViewSet,
    TransactionViewSet,
    AnalyticsSummaryView,
    AnalyticsByCategoryView,
    AnalyticsMonthlyTrendView,
)

router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="categories")
router.register("transactions", TransactionViewSet, basename="transactions")

urlpatterns = [
    path("", include(router.urls)),
    path("analytics/summary/", AnalyticsSummaryView.as_view()),
    path("analytics/by-category/", AnalyticsByCategoryView.as_view()),
    path("analytics/monthly/", AnalyticsMonthlyTrendView.as_view()),
]
