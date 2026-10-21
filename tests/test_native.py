import datetime

import pytest
from django.urls import reverse
from playwright.sync_api import expect

from demo.shop.models import Category, Product


@pytest.fixture
def products(db):
    tools = Category.objects.create(name="Tools")
    widget = Product.objects.create(
        name="Widget", sku="WIDGET-1", price="9.99", category=tools,
        released_on=datetime.date(2026, 1, 15),
    )
    Product.objects.create(
        name="Gadget", sku="GADGET-1", price="24.50", is_active=False,
        released_on=datetime.date(2026, 3, 1),
    )
    return widget


def test_field_native_admin_kit(admin_ui, admin_user):
    admin_ui.login(admin_user)
    page = admin_ui.create(Product)

    # The "Today" shortcut next to the date input.
    page.fields["released_on"].native.get_by_role("button", name="Today").click()

    today = datetime.datetime.now(datetime.timezone.utc).date()
    assert page.fields["released_on"].value == today.isoformat()


def test_row_native_admin_kit(admin_ui, admin_user, products):
    admin_ui.login(admin_user)
    page = admin_ui.list(Product)

    page.rows[0].native.locator("input.action-select").check()

    expect(page.native.locator(".action-counter")).to_have_text("1 of 2 selected")


def test_page_native_admin_kit(admin_ui, admin_user, products):
    admin_ui.login(admin_user)

    page = admin_ui.open(reverse("admin:shop_product_history", args=[products.pk]))

    assert page.works
    assert page.title == "Change history: Widget"
    expect(page.native.locator("#content-main")).to_contain_text("doesn’t have a change history")
