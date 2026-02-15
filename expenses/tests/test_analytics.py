from datetime import date
from rest_framework.test import APITestCase
from expenses.models import Category, Transaction


class AnalyticsSummaryTests(APITestCase):
    def setUp(self):
        cat = Category.objects.create(name="Food")
        Transaction.objects.create(category=cat, type="income", amount="100.00", date=date(2026, 1, 5))
        Transaction.objects.create(category=cat, type="expense", amount="40.00", date=date(2026, 1, 6))

    def test_summary_success_200(self):
        res = self.client.get("/api/analytics/summary/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("net", res.data)

    def test_summary_filters_date_range(self):
        res = self.client.get("/api/analytics/summary/?from=2026-01-06&to=2026-01-06")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["income"]["total"], "0")

    def test_summary_empty_range(self):
        res = self.client.get("/api/analytics/summary/?from=2030-01-01&to=2030-01-31")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["expense"]["total"], "0")


class AnalyticsByCategoryTests(APITestCase):
    def setUp(self):
        food = Category.objects.create(name="Food")
        rent = Category.objects.create(name="Rent")
        Transaction.objects.create(category=food, type="expense", amount="10.00", date=date(2026, 1, 1))
        Transaction.objects.create(category=rent, type="expense", amount="50.00", date=date(2026, 1, 2))

    def test_by_category_success_200(self):
        res = self.client.get("/api/analytics/by-category/?type=expense")
        self.assertEqual(res.status_code, 200)
        self.assertIn("results", res.data)

    def test_by_category_invalid_type_400(self):
        res = self.client.get("/api/analytics/by-category/?type=wrong")
        self.assertEqual(res.status_code, 400)

    def test_by_category_ordering_desc(self):
        res = self.client.get("/api/analytics/by-category/?type=expense&order=desc")
        self.assertEqual(res.status_code, 200)
        totals = [float(r["total"]) for r in res.data["results"]]
        self.assertEqual(totals, sorted(totals, reverse=True))


class AnalyticsMonthlyTrendTests(APITestCase):
    def setUp(self):
        cat = Category.objects.create(name="General")
        Transaction.objects.create(category=cat, type="expense", amount="10.00", date=date(2026, 1, 10))
        Transaction.objects.create(category=cat, type="expense", amount="20.00", date=date(2026, 2, 10))

    def test_monthly_success_200(self):
        res = self.client.get("/api/analytics/monthly/?year=2026&type=expense")
        self.assertEqual(res.status_code, 200)
        self.assertIn("results", res.data)

    def test_monthly_invalid_year_400(self):
        res = self.client.get("/api/analytics/monthly/?year=abc&type=expense")
        self.assertEqual(res.status_code, 400)

    def test_monthly_invalid_type_400(self):
        res = self.client.get("/api/analytics/monthly/?year=2026&type=wrong")
        self.assertEqual(res.status_code, 400)
