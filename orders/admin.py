
from django.contrib import admin, messages

from .models import Order, OrderItem
from .services import (
    cancel_order,
    dispatch_order,
    mark_order_delivered,
)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "order_number",
        "customer_name",
        "phone",
        "status",
        "payment_status",
        "created_at",
    )

    list_filter = ("status", "payment_status", "created_at")
    search_fields = ("customer_name", "phone", "order_number")
    inlines = [OrderItemInline]

    actions = [
        "cancel_selected_orders",
        "dispatch_selected_orders",
        "deliver_selected_orders",
    ]

    @admin.action(description="Cancel selected orders and release stock")
    def cancel_selected_orders(self, request, queryset):
        cancelled = 0
        failed = 0

        for order in queryset:
            try:
                cancel_order(order.pk)
                cancelled += 1
            except ValueError as error:
                failed += 1
                self.message_user(
                    request,
                    f"Order {order.order_number}: {error}",
                    level=messages.ERROR,
                )

        if cancelled:
            self.message_user(
                request,
                f"{cancelled} order(s) cancelled and stock released.",
                level=messages.SUCCESS,
            )

        if failed:
            self.message_user(
                request,
                f"{failed} order(s) could not be cancelled.",
                level=messages.WARNING,
            )

    @admin.action(description="Dispatch selected orders and deduct stock")
    def dispatch_selected_orders(self, request, queryset):
        dispatched = 0
        failed = 0

        for order in queryset:
            try:
                dispatch_order(order.pk)
                dispatched += 1
            except ValueError as error:
                failed += 1
                self.message_user(
                    request,
                    f"Order {order.order_number}: {error}",
                    level=messages.ERROR,
                )

        if dispatched:
            self.message_user(
                request,
                f"{dispatched} order(s) dispatched and stock deducted.",
                level=messages.SUCCESS,
            )

        if failed:
            self.message_user(
                request,
                f"{failed} order(s) could not be dispatched.",
                level=messages.WARNING,
            )

    @admin.action(description="Mark selected orders as delivered")
    def deliver_selected_orders(self, request, queryset):
        delivered = 0
        failed = 0

        for order in queryset:
            try:
                mark_order_delivered(order.pk)
                delivered += 1
            except ValueError as error:
                failed += 1
                self.message_user(
                    request,
                    f"Order {order.order_number}: {error}",
                    level=messages.ERROR,
                )

        if delivered:
            self.message_user(
                request,
                f"{delivered} order(s) marked as delivered.",
                level=messages.SUCCESS,
            )

        if failed:
            self.message_user(
                request,
                f"{failed} order(s) could not be delivered.",
                level=messages.WARNING,
            )


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("order", "variant", "quantity", "unit_price")
