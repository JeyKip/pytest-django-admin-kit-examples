import datetime

import pytest

from demo.shop.models import Category, Product


@pytest.fixture
def tools(db):
    return Category.objects.create(name="Tools")


def test_save_create_form_admin_kit(admin_ui, admin_user, tools):
    admin_ui.login(admin_user)
    page = admin_ui.create(Product)
    page.populate(
        name="Widget",
        sku="WIDGET-1",
        price="19.99",
        released_on="2026-10-20",
        category=tools,
    )

    result = page.save()

    assert result.success
    assert result.redirected_to_list(Product)
    assert result.page.works
    assert result.page.count == 1


def test_save_edit_form_admin_kit(admin_ui, admin_user, tools):
    product = Product.objects.create(
        name="Widget", sku="WIDGET-1", price="19.99", category=tools,
        released_on=datetime.date(2026, 10, 20),
    )
    admin_ui.login(admin_user)
    page = admin_ui.edit(product)
    page.populate(name="Gadget")

    result = page.save()

    assert result.success
    assert result.redirected_to_list(Product)
    assert result.page.works
    assert result.page.contains({"name": "Gadget", "sku": "WIDGET-1"})
