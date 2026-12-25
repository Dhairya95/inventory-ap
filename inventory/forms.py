from django import forms

from .models import Category, Product, StockMovement


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name"]


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        # "quantity" is left out: it changes only through stock in/out.
        fields = ["name", "sku", "category", "price", "reorder_level"]


class MovementForm(forms.Form):
    kind = forms.ChoiceField(label="Type", choices=StockMovement.KINDS)
    quantity = forms.IntegerField(min_value=1, max_value=1_000_000)
    note = forms.CharField(max_length=200, required=False)
