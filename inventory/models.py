from django.db import models
from django.conf import settings
from products.models import Product, ProductVariant

class InventoryHistory(models.Model):
    CHANGE_CHOICES = (
        ('SALE', 'Deduction via Sale'),
        ('CANCEL_RETURN', 'Restoration via Order Cancellation'),
        ('RESTOCK', 'Restocked by Seller'),
        ('ADJUSTMENT', 'Manual Adjustment'),
    )

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='inventory_logs')
    variant = models.ForeignKey(ProductVariant, on_delete=models.SET_NULL, null=True, blank=True)
    quantity_changed = models.IntegerField(help_text="Negative for deductions, positive for additions")
    balance_after = models.PositiveIntegerField()
    change_type = models.CharField(max_length=20, choices=CHANGE_CHOICES, default='SALE')
    order_id = models.CharField(max_length=50, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.product.name} ({self.change_type}: {self.quantity_changed}) Balance: {self.balance_after}"
