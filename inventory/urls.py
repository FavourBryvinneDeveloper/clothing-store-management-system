
from django.urls import path
from . import views

app_name = "inventory"

urlpatterns = [
    path("staff/", views.staff_dashboard, name="staff_dashboard"),
    path("staff/physical-sale/", views.physical_sale, name="physical_sale"),
    path("staff/receive-stock/", views.receive_stock, name="receive_stock"),
    path("staff/stock-history/", views.stock_history, name="stock_history"),
]
