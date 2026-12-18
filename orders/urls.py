
from django.urls import path
from . import views

app_name = "orders"

urlpatterns = [
    # Customer shopping
    path("cart/", views.cart, name="cart"),
    path("cart/add/<int:variant_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/remove/<int:variant_id>/", views.remove_from_cart, name="remove_from_cart"),
    path("checkout/", views.checkout, name="checkout"),

    # Staff order management
    path("staff/orders/", views.staff_orders, name="staff_orders"),
    path("staff/orders/<int:order_id>/confirm/", views.confirm_order, name="confirm_order"),
    path("staff/orders/<int:order_id>/process/", views.process_order, name="process_order"),
    path("staff/orders/<int:order_id>/dispatch/", views.staff_dispatch_order, name="staff_dispatch_order"),
    path("staff/orders/<int:order_id>/deliver/", views.staff_deliver_order, name="staff_deliver_order"),
    path("staff/orders/<int:order_id>/cancel/", views.staff_cancel_order, name="staff_cancel_order"),
]
