from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta
from .models import Sale


def get_today_sales():
    today = timezone.now().date()

    sales = Sale.objects.filter(sale_date__date=today)

    return {
        "items_sold": sales.aggregate(total=Sum("quantity_sold"))["total"] or 0,
        "revenue": sales.aggregate(total=Sum("total_price"))["total"] or 0,
        "sales": sales
    }



def get_week_sales():
    today = timezone.now()
    start_week = today - timedelta(days=today.weekday())

    sales = Sale.objects.filter(sale_date__date__gte=start_week.date())

    return {
        "items_sold": sales.aggregate(total=Sum("quantity_sold"))["total"] or 0,
        "revenue": sales.aggregate(total=Sum("total_price"))["total"] or 0,
        "sales": sales
    }


def get_month_sales():
    today = timezone.now()

    sales = Sale.objects.filter(
        sale_date__year=today.year,
        sale_date__month=today.month
    )

    return {
        "items_sold": sales.aggregate(total=Sum("quantity_sold"))["total"] or 0,
        "revenue": sales.aggregate(total=Sum("total_price"))["total"] or 0,
        "sales": sales
    }
