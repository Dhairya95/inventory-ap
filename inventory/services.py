"""Business rules: the only place where stock quantity changes."""
from django.db import transaction

from .models import Product, StockMovement


class NotEnoughStock(Exception):
    pass


@transaction.atomic
def move_stock(product_id, kind, quantity, user, note=""):
    # Lock the row so two people cannot change the same stock at once.
    product = Product.objects.select_for_update().get(pk=product_id)
    if kind == StockMovement.OUT:
        if quantity > product.quantity:
            raise NotEnoughStock(f"Only {product.quantity} in stock.")
        product.quantity -= quantity
    else:
        product.quantity += quantity
    product.save(update_fields=["quantity"])
    return StockMovement.objects.create(
        product=product, kind=kind, quantity=quantity, user=user, note=note)
