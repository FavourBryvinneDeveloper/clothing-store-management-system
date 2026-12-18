
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.http import require_POST
from django.db import transaction
from django.db.models import F

from catalog.models import ProductVariant
from .models import Order, OrderItem
from .services import (
    cancel_order,
    dispatch_order,
    mark_order_delivered,
)
from inventory.models import StockMovement


def staff_check(user):
    return user.is_staff


def cart(request):
    cart_items = request.session.get("cart", {})
    items = []
    total = 0

    for variant_id, quantity in cart_items.items():
        variant = get_object_or_404(
            ProductVariant.objects.select_related("product"),
            pk=variant_id,
            product__is_active=True
        )

        subtotal = variant.product.price * quantity
        total += subtotal

        items.append({
            "variant": variant,
            "quantity": quantity,
            "subtotal": subtotal,
        })

    return render(request, "orders/cart.html", {
        "items": items,
        "total": total,
    })


@require_POST
def add_to_cart(request, variant_id):
    variant = get_object_or_404(
        ProductVariant.objects.select_related("product"),
        pk=variant_id,
        product__is_active=True
    )

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1

    if quantity < 1:
        messages.error(request, "Please enter a valid quantity.")
        return redirect("catalog:product_detail", pk=variant.product_id)

    available = variant.stock_quantity - variant.reserved_quantity
    cart_items = request.session.get("cart", {})
    current_quantity = int(cart_items.get(str(variant.id), 0))

    if current_quantity + quantity > available:
        messages.error(request, "Not enough stock available.")
        return redirect("catalog:product_detail", pk=variant.product_id)

    cart_items[str(variant.id)] = current_quantity + quantity
    request.session["cart"] = cart_items

    messages.success(request, "Product added to your cart.")
    return redirect("orders:cart")


@require_POST
def remove_from_cart(request, variant_id):
    cart_items = request.session.get("cart", {})
    cart_items.pop(str(variant_id), None)
    request.session["cart"] = cart_items

    messages.success(request, "Product removed from your cart.")
    return redirect("orders:cart")


def checkout(request):
    cart_items = request.session.get("cart", {})

    if not cart_items:
        messages.error(request, "Your cart is empty.")
        return redirect("orders:cart")

    if request.method == "POST":
        customer_name = request.POST.get("customer_name", "").strip()
        phone = request.POST.get("phone", "").strip()
        delivery_address = request.POST.get("delivery_address", "").strip()
        notes = request.POST.get("notes", "").strip()

        if not customer_name or not phone or not delivery_address:
            messages.error(request, "Please complete all required fields.")
            return render(request, "orders/checkout.html")

        try:
            with transaction.atomic():
                order = Order.objects.create(
                    customer_name=customer_name,
                    phone=phone,
                    delivery_address=delivery_address,
                    notes=notes,
                )

                for variant_id, quantity in cart_items.items():
                    quantity = int(quantity)

                    updated = ProductVariant.objects.filter(
                        pk=int(variant_id),
                        product__is_active=True,
                        stock_quantity__gte=F("reserved_quantity") + quantity
                    ).update(
                        reserved_quantity=F("reserved_quantity") + quantity
                    )

                    if updated != 1:
                        raise ValueError(
                            "Some items are no longer available in the requested quantity."
                        )

                    variant = ProductVariant.objects.select_related(
                        "product"
                    ).get(pk=int(variant_id))

                    OrderItem.objects.create(
                        order=order,
                        variant=variant,
                        quantity=quantity,
                        unit_price=variant.product.price,
                    )

                    StockMovement.objects.create(
                        variant=variant,
                        movement_type=StockMovement.MovementType.ORDER_RESERVED,
                        quantity=quantity,
                        reference=str(order.order_number),
                        note="Stock reserved for an online customer order.",
                        created_by=None,
                    )

        except (ValueError, TypeError):
            messages.error(
                request,
                "We could not place your order. Please check your cart and available stock."
            )
            return redirect("orders:cart")

        request.session["cart"] = {}

        return render(request, "orders/order_success.html", {
            "order": order,
        })

    return render(request, "orders/checkout.html")


@login_required
@user_passes_test(staff_check)
def staff_orders(request):
    orders = Order.objects.prefetch_related(
        "items__variant__product"
    ).order_by("-created_at")

    return render(request, "orders/staff_orders.html", {
        "orders": orders,
    })


@login_required
@user_passes_test(staff_check)
@require_POST
def confirm_order(request, order_id):
    order = get_object_or_404(Order, pk=order_id)

    if order.status != Order.Status.NEW:
        messages.error(request, "Only new orders can be confirmed.")
    else:
        order.status = Order.Status.CONFIRMED
        order.save(update_fields=["status"])
        messages.success(request, "Order confirmed successfully.")

    return redirect("orders:staff_orders")


@login_required
@user_passes_test(staff_check)
@require_POST
def process_order(request, order_id):
    order = get_object_or_404(Order, pk=order_id)

    if order.status != Order.Status.CONFIRMED:
        messages.error(request, "Only confirmed orders can be processed.")
    else:
        order.status = Order.Status.PROCESSING
        order.save(update_fields=["status"])
        messages.success(request, "Order moved to processing.")

    return redirect("orders:staff_orders")


@login_required
@user_passes_test(staff_check)
@require_POST
def staff_dispatch_order(request, order_id):
    try:
        order = dispatch_order(order_id)
        messages.success(request, "Order dispatched successfully.")
    except (ValueError, Order.DoesNotExist):
        messages.error(request, "The order could not be dispatched.")

    return redirect("orders:staff_orders")


@login_required
@user_passes_test(staff_check)
@require_POST
def staff_deliver_order(request, order_id):
    try:
        mark_order_delivered(order_id)
        messages.success(request, "Order marked as delivered.")
    except (ValueError, Order.DoesNotExist):
        messages.error(request, "The order could not be marked as delivered.")

    return redirect("orders:staff_orders")


@login_required
@user_passes_test(staff_check)
@require_POST
def staff_cancel_order(request, order_id):
    try:
        cancel_order(order_id)
        messages.success(request, "Order cancelled and reserved stock released.")
    except (ValueError, Order.DoesNotExist):
        messages.error(request, "The order could not be cancelled.")

    return redirect("orders:staff_orders")
