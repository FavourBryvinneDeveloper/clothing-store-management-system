
from django.db import transaction
from django.db.models import F

from .models import Order, OrderItem
from catalog.models import ProductVariant
from inventory.models import StockMovement


@transaction.atomic
def cancel_order(order_id):
    order = Order.objects.select_for_update().get(pk=order_id)

    if order.status == "CANCELLED":
        raise ValueError("This order has already been cancelled.")

    if order.status in ["DISPATCHED", "DELIVERED"]:
        raise ValueError(
            "A dispatched or delivered order cannot be cancelled."
        )

    items = OrderItem.objects.filter(order=order)

    for item in items:
        updated = ProductVariant.objects.filter(
            pk=item.variant_id,
            reserved_quantity__gte=item.quantity,
        ).update(
            reserved_quantity=F("reserved_quantity") - item.quantity
        )

        if updated != 1:
            raise ValueError(
                "Could not release reserved stock. Please check inventory."
            )

        StockMovement.objects.create(
            variant=item.variant,
            movement_type=StockMovement.MovementType.RESERVATION_RELEASED,
            quantity=item.quantity,
            reference=str(order.order_number),
            note="Reservation released after order cancellation.",
            created_by=None,
        )

    order.status = "CANCELLED"
    order.save(update_fields=["status"])

    return order

@transaction.atomic
def dispatch_order(order_id):
    order = Order.objects.select_for_update().get(pk=order_id)

    if order.status == "DISPATCHED":
        raise ValueError("This order has already been dispatched.")

    if order.status in ["CANCELLED", "DELIVERED"]:
        raise ValueError("This order cannot be dispatched.")

    items = OrderItem.objects.filter(order=order)

    for item in items:
        updated = ProductVariant.objects.filter(
            pk=item.variant_id,
            stock_quantity__gte=item.quantity,
            reserved_quantity__gte=item.quantity,
        ).update(
            stock_quantity=F("stock_quantity") - item.quantity,
            reserved_quantity=F("reserved_quantity") - item.quantity,
        )

        if updated != 1:
            raise ValueError(
                "Could not complete dispatch. Please check inventory."
            )

        StockMovement.objects.create(
            variant=item.variant,
            movement_type=StockMovement.MovementType.ONLINE_SALE,
            quantity=item.quantity,
            reference=str(order.order_number),
            note="Stock deducted after online order dispatch.",
            created_by=None,
        )

    order.status = "DISPATCHED"
    order.save(update_fields=["status"])

    return order

@transaction.atomic
def mark_order_delivered(order_id):
    order = Order.objects.select_for_update().get(pk=order_id)

    if order.status == "DELIVERED":
        raise ValueError("This order is already marked as delivered.")

    if order.status != "DISPATCHED":
        raise ValueError(
            "Only dispatched orders can be marked as delivered."
        )

    order.status = "DELIVERED"
    order.save(update_fields=["status"])

    return order
