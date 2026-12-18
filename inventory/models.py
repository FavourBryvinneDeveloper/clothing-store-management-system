from django.conf import settings
from django.db import models

class StockMovement(models.Model):
    class MovementType(models.TextChoices):
        RESTOCK = "RESTOCK", "Stock received"
        PHYSICAL_SALE = "PHYSICAL_SALE", "Physical shop sale"
        ONLINE_SALE = "ONLINE_SALE", "Online sale"
        ORDER_RESERVED = "ORDER_RESERVED", "Online order reserved"
        RESERVATION_RELEASED = "RELEASED", "Reservation released"
        ADJUSTMENT = "ADJUSTMENT", "Stock adjustment"

    variant = models.ForeignKey(
        "catalog.ProductVariant",
        on_delete=models.PROTECT,
        related_name="movements"
    )
    movement_type = models.CharField(
        max_length=20, choices=MovementType.choices
    )
    quantity = models.PositiveIntegerField()
    reference = models.CharField(max_length=100, blank=True)
    note = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_movement_type_display()}: {self.quantity}"
