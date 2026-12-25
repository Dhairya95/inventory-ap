from django.contrib import admin

from .models import Category, Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "sku", "category", "quantity", "price"]
    search_fields = ["name", "sku"]
    readonly_fields = ["quantity"]


admin.site.register(Category)
