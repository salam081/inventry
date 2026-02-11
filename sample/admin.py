from django.contrib import admin
from .models import Product, ProductSellingPlan, Sale


class ProductSellingPlanInline(admin.StackedInline):
    model = ProductSellingPlan
    extra = 0
    readonly_fields = ('total_sale_value', 'is_in_stock')


class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'stock_quantity', 'category', 'is_in_stock')
    search_fields = ('name', 'barcode', 'category')
    inlines = [ProductSellingPlanInline]


class SaleAdmin(admin.ModelAdmin):
    list_display = ('product', 'quantity_sold', 'total_price', 'profit', 'sale_date', 'sold_by')
    readonly_fields = ('total_price', 'profit')
    list_filter = ('sale_date', 'sold_by')
    search_fields = ('product__product_item__name',)


admin.site.register(Product, ProductAdmin)
admin.site.register(Sale, SaleAdmin)
