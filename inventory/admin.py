from django.contrib import admin
from .models import StockMovement

@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = (
        "variant", "movement_type", "quantity", "created_by", "created_at"
    )
    list_filter = ("movement_type", "created_at")
    search_fields = ("variant__product__name", "reference")
