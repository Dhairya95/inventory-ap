from django.conf import settings
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=150)
    sku = models.CharField("SKU (product code)", max_length=50, unique=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT,
                                 related_name="products")
    price = models.PositiveIntegerField("Price (yen)", default=0)
    quantity = models.PositiveIntegerField(default=0)
    reorder_level = models.PositiveIntegerField(
        default=5, help_text="Show a warning when stock is at or below this.")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.sku})"

    @property
    def is_low(self):
        return self.quantity <= self.reorder_level


class StockMovement(models.Model):
    IN = "IN"
    OUT = "OUT"
    KINDS = [(IN, "Stock in"), (OUT, "Stock out")]

    product = models.ForeignKey(Product, on_delete=models.CASCADE,
                                related_name="movements")
    kind = models.CharField("Type", max_length=3, choices=KINDS)
    quantity = models.PositiveIntegerField()
    note = models.CharField(max_length=200, blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True,
                             on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
