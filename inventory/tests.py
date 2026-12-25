from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Category, Product


class InventoryTests(TestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_user("tester", password="x"))
        category = Category.objects.create(name="Drinks")
        self.product = Product.objects.create(
            name="Cola", sku="C1", category=category, price=150)
        self.url = reverse("product_detail", args=[self.product.pk])

    def move(self, kind, quantity):
        response = self.client.post(self.url, {"kind": kind, "quantity": quantity})
        self.product.refresh_from_db()
        return response

    def test_stock_in_and_out(self):
        self.move("IN", 10)
        self.move("OUT", 3)
        self.assertEqual(self.product.quantity, 7)
        self.assertEqual(self.product.movements.count(), 2)

    def test_cannot_take_more_than_stock(self):
        response = self.move("OUT", 1)
        self.assertContains(response, "Only 0 in stock.")
        self.assertEqual(self.product.quantity, 0)

    def test_edit_keeps_quantity(self):
        self.move("IN", 4)
        self.client.post(reverse("product_edit", args=[self.product.pk]), {
            "name": "Cola Zero", "sku": "C1", "price": 160,
            "category": self.product.category_id, "reorder_level": 2})
        self.product.refresh_from_db()
        self.assertEqual((self.product.name, self.product.quantity), ("Cola Zero", 4))

    def test_pages_load(self):
        self.move("IN", 1)
        for name in ["dashboard", "product_list", "product_new",
                     "category_list", "history"]:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)
        self.assertContains(self.client.get(self.url), "Cola")
        delete = reverse("product_delete", args=[self.product.pk])
        self.assertEqual(self.client.get(delete).status_code, 200)
        self.client.post(delete)
        self.assertFalse(Product.objects.exists())

    def test_login_required(self):
        self.client.logout()
        self.assertEqual(self.client.get("/").status_code, 302)
        self.assertEqual(self.client.get("/login/").status_code, 200)
