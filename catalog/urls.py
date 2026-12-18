
from django.urls import path
from . import views

app_name = "catalog"

urlpatterns = [
    # Customer pages
    path("", views.home, name="home"),
    path(
        "product/<int:pk>/",
        views.product_detail,
        name="product_detail"
    ),

    # Staff product management
    path(
        "staff/products/",
        views.staff_products,
        name="staff_products"
    ),
    path(
        "staff/products/add/",
        views.add_product,
        name="add_product"
    ),
    path(
        "staff/products/<int:pk>/edit/",
        views.edit_product,
        name="edit_product"
    ),

    # Staff variant management
    path(
        "staff/variants/",
        views.staff_variants,
        name="staff_variants"
    ),
    path(
        "staff/variants/add/",
        views.add_variant,
        name="add_variant"
    ),
    path(
        "staff/variants/<int:pk>/edit/",
        views.edit_variant,
        name="edit_variant"
    ),
]

