import datetime
from decimal import Decimal

import pytest
from django_admin_kit.normalize import Normalizers

from demo.shop.models import Product
from demo.shop.rules import as_decimal


@pytest.fixture
def product(db):
    return Product.objects.create(
        name="Widget", sku="WIDGET-1", price="9.99", is_active=False,
        released_on=datetime.date(2026, 1, 15),
    )


def test_default_number_admin_kit(admin_ui, admin_user, product):
    admin_ui.login(admin_user)
    page = admin_ui.list(Product)

    assert page.rows[0]["price"].value == "9.99"


@pytest.mark.parametrize("admin_ui_normalizers", [Normalizers({"number": as_decimal})])
def test_custom_number_admin_kit(admin_ui, admin_user, product):
    admin_ui.login(admin_user)
    page = admin_ui.list(Product)

    assert page.rows[0]["price"].value == Decimal("9.99")
    assert page.contains({"name": "Widget", "price": Decimal("9.99")})
