
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.db.models import F

from catalog.models import ProductVariant, Product
from orders.models import Order
from .models import StockMovement


def staff_check(user):
    return user.is_staff


@login_required
@user_passes_test(staff_check)
def staff_dashboard(request):
    variants = ProductVariant.objects.filter(
        product__is_active=True
    ).select_related("product").annotate(
        available_stock=F("stock_quantity") - F("reserved_quantity")
    )

    context = {
        "total_products": Product.objects.filter(
            is_active=True
        ).count(),

        "total_variants": ProductVariant.objects.filter(
            product__is_active=True
        ).count(),

        "total_orders": Order.objects.count(),

        "new_orders": Order.objects.filter(
            status="NEW"
        ).count(),

        "processing_orders": Order.objects.filter(
            status__in=["CONFIRMED", "PROCESSING"]
        ).count(),

        "dispatched_orders": Order.objects.filter(
            status="DISPATCHED"
        ).count(),

        "recent_orders": Order.objects.order_by(
            "-created_at"
        )[:5],

        "low_stock_variants": variants.filter(
            available_stock__gt=0,
            available_stock__lte=2
        ),

        "out_of_stock_variants": variants.filter(
            available_stock__lte=0
        ),
    }

    return render(
        request,
        "inventory/staff_dashboard.html",
        context
    )


@login_required
@user_passes_test(staff_check)
def physical_sale(request):
    if request.method == "POST":
        variant_id = request.POST.get("variant_id")

        try:
            quantity = int(request.POST.get("quantity", 0))

            if quantity < 1:
                raise ValueError

            with transaction.atomic():
                updated = ProductVariant.objects.filter(
                    pk=variant_id,
                    product__is_active=True,
                    stock_quantity__gte=F("reserved_quantity") + quantity
                ).update(
                    stock_quantity=F("stock_quantity") - quantity
                )

                if updated != 1:
                    raise ValueError(
                        "Not enough available stock for this sale."
                    )

                variant = ProductVariant.objects.get(pk=variant_id)

                StockMovement.objects.create(
                    variant=variant,
                    movement_type=StockMovement.MovementType.PHYSICAL_SALE,
                    quantity=quantity,
                    reference="PHYSICAL-SALE",
                    note="Recorded through the physical sales page.",
                    created_by=request.user,
                )

            messages.success(
                request,
                "Physical sale recorded successfully."
            )

        except (ValueError, TypeError):
            messages.error(
                request,
                "Sale not recorded. Please check the quantity and available stock."
            )

        return redirect("inventory:physical_sale")

    variants = ProductVariant.objects.filter(
        product__is_active=True
    ).select_related("product").order_by("product__name")

    return render(request, "inventory/physical_sale.html", {
        "variants": variants
    })


@login_required
@user_passes_test(staff_check)
def receive_stock(request):
    if request.method == "POST":
        variant_id = request.POST.get("variant_id")

        try:
            quantity = int(request.POST.get("quantity", 0))

            if quantity < 1:
                raise ValueError

            with transaction.atomic():
                updated = ProductVariant.objects.filter(
                    pk=variant_id,
                    product__is_active=True
                ).update(
                    stock_quantity=F("stock_quantity") + quantity
                )

                if updated != 1:
                    raise ValueError("Product not found.")

                variant = ProductVariant.objects.get(pk=variant_id)

                StockMovement.objects.create(
                    variant=variant,
                    movement_type=StockMovement.MovementType.RESTOCK,
                    quantity=quantity,
                    reference="STOCK-RECEIVED",
                    note="New stock received by the shop.",
                    created_by=request.user,
                )

            messages.success(
                request,
                "New stock recorded successfully."
            )

        except (ValueError, TypeError):
            messages.error(
                request,
                "Stock was not recorded. Check your entries."
            )

        return redirect("inventory:receive_stock")

    variants = ProductVariant.objects.filter(
        product__is_active=True
    ).select_related("product").order_by("product__name")

    return render(request, "inventory/receive_stock.html", {
        "variants": variants
    })


@login_required
@user_passes_test(staff_check)
def stock_history(request):
    movements = StockMovement.objects.select_related(
        "variant",
        "variant__product",
        "created_by"
    ).all()

    return render(request, "inventory/stock_history.html", {
        "movements": movements,
    })
