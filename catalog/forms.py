
from django import forms
from .models import Product, ProductVariant


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            "name",
            "category",
            "description",
            "price",
            "image",
            "is_active",
        ]

        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter product name",
            }),
            "category": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. Dresses, Shoes, Tops",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Describe the product",
            }),
            "price": forms.NumberInput(attrs={
                "class": "form-control",
                "step": "0.01",
                "min": "0",
                "placeholder": "Enter price in KSh",
            }),
        }


class ProductVariantForm(forms.ModelForm):
    class Meta:
        model = ProductVariant
        fields = [
            "product",
            "size",
            "color",
            "sku",
        ]

        widgets = {
            "product": forms.Select(attrs={
                "class": "form-control",
            }),
            "size": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. S, M, L, XL or Free Size",
            }),
            "color": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter colour",
            }),
            "sku": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Optional product code",
            }),
        }
