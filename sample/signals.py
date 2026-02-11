from django.db.models.signals import post_delete
from django.dispatch import receiver
from .models import Sale

@receiver(post_delete, sender=Sale)
def restore_stock_on_delete(sender, instance, **kwargs):
    """Restore stock when a sale is deleted"""
    product_item = instance.product.product_item
    product_item.stock_quantity += instance.quantity_sold
    product_item.save()
