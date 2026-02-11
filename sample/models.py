from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone




class Product(models.Model):
    """Model for products in inventory"""
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)  # cost price
    stock_quantity = models.PositiveIntegerField(default=0)
    barcode = models.CharField(max_length=100, blank=True, null=True, unique=True)
    category = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - ₦{self.price}"

    @property
    def is_in_stock(self):
        return self.stock_quantity > 0


class ProductSellingPlan(models.Model):
    """Selling plan for a product"""
    product_item = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='selling_plan')
    selling_price_per_unit = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=0)  # planned quantity to sell
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    date_created = models.DateField(auto_now_add=True)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name = "Product Selling Plan"
        verbose_name_plural = "Product Selling Plans"

    def __str__(self):
        return f"{self.product_item.name} | ₦{self.selling_price_per_unit} | {self.quantity} units"

    @property
    def total_sale_value(self):
        """Total value for the planned quantity"""
        return self.selling_price_per_unit * self.quantity

    @property
    def is_in_stock(self):
        """Check if the product is in stock"""
        return self.product_item.is_in_stock


class Sale(models.Model):
    """Model for recording actual sales transactions"""
    product = models.ForeignKey(ProductSellingPlan, on_delete=models.CASCADE, related_name='sales')
    quantity_sold = models.PositiveIntegerField()
    total_price = models.DecimalField(max_digits=12, decimal_places=2, blank=True)
    sale_date = models.DateTimeField(default=timezone.now)
    sold_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.TextField(blank=True, null=True)
    session = models.ForeignKey('SalesSession', on_delete=models.PROTECT, null=True, blank=True, related_name="sales")

    class Meta:
        ordering = ['-sale_date']

    def __str__(self):
        return f"{self.product.product_item.name} - {self.quantity_sold} units on {self.sale_date.strftime('%Y-%m-%d %H:%M')}"

    @property
    def profit(self):
        """Profit for this sale"""
        cost = self.product.product_item.price * self.quantity_sold
        return self.total_price - cost

    def save(self, *args, **kwargs):
        product_item = self.product.product_item
        is_new = self.pk is None

        if is_new and self.quantity_sold > product_item.stock_quantity:
            raise ValueError(
                f"Not enough stock for {product_item.name}. "
                f"Available: {product_item.stock_quantity}"
            )

        self.total_price = self.product.selling_price_per_unit * self.quantity_sold

        super().save(*args, **kwargs)

        if is_new:
            product_item.stock_quantity -= self.quantity_sold
            product_item.save()
    
            
class SalesSession(models.Model):
    date = models.DateField(unique=True)
    opened_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    is_closed = models.BooleanField(default=False)
    opened_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="opened_sessions")
    closed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="closed_sessions")

    def __str__(self):
        return f"Session {self.date} ({'Closed' if self.is_closed else 'Open'})"

    @property
    def total_sales(self):
        return sum(s.total_price for s in self.sales.all())
            