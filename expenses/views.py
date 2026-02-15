from decimal import Decimal

from django.db.models import Sum, Avg, Count
from django.db.models.functions import TruncMonth

from rest_framework.viewsets import ModelViewSet
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError

from .models import Category, Transaction
from .serializers import CategorySerializer, TransactionSerializer


class CategoryViewSet(ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class TransactionViewSet(ModelViewSet):
    queryset = Transaction.objects.select_related("category").all()
    serializer_class = TransactionSerializer


class AnalyticsSummaryView(APIView):
    def get(self, request):
        qs = Transaction.objects.all()

        date_from = request.query_params.get("from")
        date_to = request.query_params.get("to")

        if date_from:
            qs = qs.filter(date__gte=date_from)
        if date_to:
            qs = qs.filter(date__lte=date_to)

        income = qs.filter(type=Transaction.INCOME).aggregate(
            total=Sum("amount"),
            average=Avg("amount"),
        )
        expense = qs.filter(type=Transaction.EXPENSE).aggregate(
            total=Sum("amount"),
            average=Avg("amount"),
        )

        income_total = income["total"] or Decimal("0")
        expense_total = expense["total"] or Decimal("0")

        return Response({
            "filters": {"from": date_from, "to": date_to},
            "income": {"total": str(income_total), "average": str(income["average"] or Decimal("0"))},
            "expense": {"total": str(expense_total), "average": str(expense["average"] or Decimal("0"))},
            "net": str(income_total - expense_total),
        })


class AnalyticsByCategoryView(APIView):
    def get(self, request):
        tx_type = request.query_params.get("type")
        order = request.query_params.get("order", "desc")  # asc|desc

        if tx_type not in (Transaction.INCOME, Transaction.EXPENSE):
            raise ValidationError({"type": "Must be 'income' or 'expense'."})

        if order not in ("asc", "desc"):
            raise ValidationError({"order": "Must be 'asc' or 'desc'."})

        rows = (
            Transaction.objects.filter(type=tx_type)
            .values("category_id", "category__name")
            .annotate(total=Sum("amount"), count=Count("id"))
        ).order_by("total" if order == "asc" else "-total")

        return Response({
            "type": tx_type,
            "order": order,
            "results": [
                {
                    "category_id": r["category_id"],
                    "category": r["category__name"],
                    "total": str(r["total"] or 0),
                    "count": r["count"],
                }
                for r in rows
            ],
        })


class AnalyticsMonthlyTrendView(APIView):
    def get(self, request):
        year = request.query_params.get("year")
        tx_type = request.query_params.get("type")

        if not year or not year.isdigit():
            return Response({"detail": "year is required and must be a number."}, status=400)

        if tx_type not in (Transaction.INCOME, Transaction.EXPENSE):
            return Response({"detail": "type must be 'income' or 'expense'."}, status=400)

        rows = (
            Transaction.objects.filter(date__year=int(year), type=tx_type)
            .annotate(month=TruncMonth("date"))
            .values("month")
            .annotate(total=Sum("amount"))
            .order_by("month")
        )

        return Response({
            "year": int(year),
            "type": tx_type,
            "results": [
                {"month": r["month"].strftime("%Y-%m"), "total": str(r["total"] or 0)}
                for r in rows
            ],
        })
