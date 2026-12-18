
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test

from .models import Product, ProductVariant
from .forms import ProductForm, ProductVariantForm


def staff_check(user):
    return user.is_staff


# CUSTOMER PAGES

def home(request):
    products = Product.objects.filter(
        is_active=True
    ).prefetch_related("variants")

    return render(request, "catalog/home.html", {
        "products": products
    })


def product_detail(request, pk):
    product = get_object_or_404(
        Product.objects.prefetch_related("variants"),
        pk=pk,
        is_active=True
    )

    return render(request, "catalog/product_detail.html", {
        "product": product
    })


# STAFF PRODUCT MANAGEMENT

@login_required
@user_passes_test(staff_check)
def staff_products(request):
    products = Product.objects.prefetch_related(
        "variants"
    ).order_by("-created_at")

    return render(request, "catalog/staff_products.html", {
        "products": products
    })


@login_required
@user_passes_test(staff_check)
def add_product(request):
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            messages.success(request, "Product added successfully.")
            return redirect("catalog:staff_products")
    else:
        form = ProductForm()

    return render(request, "catalog/product_form.html", {
        "form": form,
        "page_title": "Add New Product",
    })


@login_required
@user_passes_test(staff_check)
def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == "POST":
        form = ProductForm(
            request.POST,
            request.FILES,
            instance=product
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Product updated successfully.")
            return redirect("catalog:staff_products")
    else:
        form = ProductForm(instance=product)

    return render(request, "catalog/product_form.html", {
        "form": form,
        "page_title": "Edit Product",
        "product": product,
    })


# STAFF PRODUCT VARIANT MANAGEMENT

@login_required
@user_passes_test(staff_check)
def staff_variants(request):
    variants = ProductVariant.objects.select_related(
        "product"
    ).order_by("product__name", "size", "color")

    return render(request, "catalog/staff_variants.html", {
        "variants": variants
    })


@login_required
@user_passes_test(staff_check)
def add_variant(request):
    if request.method == "POST":
        form = ProductVariantForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Product variation added successfully."
            )
            return redirect("catalog:staff_variants")
    else:
        form = ProductVariantForm()

    return render(request, "catalog/variant_form.html", {
        "form": form,
        "page_title": "Add Product Variation",
    })


@login_required
@user_passes_test(staff_check)
def edit_variant(request, pk):
    variant = get_object_or_404(ProductVariant, pk=pk)

    if request.method == "POST":
        form = ProductVariantForm(
            request.POST,
            instance=variant
        )

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Product variation updated successfully."
            )
            return redirect("catalog:staff_variants")
    else:
        form = ProductVariantForm(instance=variant)

    return render(request, "catalog/variant_form.html", {
        "form": form,
        "page_title": "Edit Product Variation",
        "variant": variant,
    })
