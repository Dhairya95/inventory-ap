from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import F, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CategoryForm, MovementForm, ProductForm
from .models import Category, Product, StockMovement
from .services import NotEnoughStock, move_stock


@login_required
def dashboard(request):
    low = Product.objects.filter(quantity__lte=F("reorder_level"))
    value = Product.objects.aggregate(total=Sum(F("price") * F("quantity")))
    return render(request, "inventory/dashboard.html", {
        "product_count": Product.objects.count(),
        "category_count": Category.objects.count(),
        "stock_value": value["total"] or 0,
        "low_count": low.count(),
        "low_products": low.select_related("category")[:10],
        "movements": StockMovement.objects.select_related("product", "user")[:8],
    })


@login_required
def product_list(request):
    products = Product.objects.select_related("category")
    search = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    if search:
        products = products.filter(
            Q(name__icontains=search) | Q(sku__icontains=search))
    if category.isdecimal():
        products = products.filter(category_id=category)
    return render(request, "inventory/product_list.html", {
        "page": Paginator(products, 10).get_page(request.GET.get("page")),
        "categories": Category.objects.all(),
        "search": search,
        "selected": category,
    })


@login_required
def product_form(request, pk=None):
    product = get_object_or_404(Product, pk=pk) if pk else None
    form = ProductForm(request.POST or None, instance=product)
    if form.is_valid():
        if product:
            # Save only the form fields, so stock is never overwritten.
            form.save(commit=False).save(update_fields=ProductForm.Meta.fields)
        else:
            product = form.save()
        messages.success(request, "Product saved.")
        return redirect("product_detail", pk=product.pk)
    return render(request, "inventory/form.html", {
        "form": form,
        "title": "Edit product" if pk else "New product",
    })


@login_required
def product_detail(request, pk):
    product = get_object_or_404(Product.objects.select_related("category"), pk=pk)
    form = MovementForm(request.POST or None)
    if form.is_valid():
        try:
            move_stock(product.pk, user=request.user, **form.cleaned_data)
        except NotEnoughStock as error:
            form.add_error("quantity", str(error))
        else:
            messages.success(request, "Stock updated.")
            return redirect("product_detail", pk=product.pk)
    return render(request, "inventory/product_detail.html", {
        "product": product,
        "form": form,
        "movements": product.movements.select_related("user")[:20],
    })


@login_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        product.delete()
        messages.success(request, "Product deleted.")
        return redirect("product_list")
    return render(request, "inventory/confirm_delete.html", {"product": product})


@login_required
def category_list(request):
    form = CategoryForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Category added.")
        return redirect("category_list")
    return render(request, "inventory/category_list.html", {
        "form": form,
        "categories": Category.objects.all(),
    })


@login_required
def history(request):
    movements = StockMovement.objects.select_related("product", "user")
    return render(request, "inventory/history.html", {
        "page": Paginator(movements, 20).get_page(request.GET.get("page")),
    })
