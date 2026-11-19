import datetime

import pytest
from django.urls import reverse
from playwright.sync_api import expect

from demo.shop.models import Category, Product


@pytest.fixture
def products(db):
    tools = Category.objects.create(name="Tools")
    Product.objects.create(
        name="Widget", sku="SKU-1", price="9.99", category=tools,
        released_on=datetime.date(2026, 1, 15),
    )
    Product.objects.create(
        name="Bolt", sku="SKU-3", price="0.50", category=tools,
        released_on=datetime.date(2026, 2, 1),
    )


def test_actions_playwright(admin_page, live_server, products):
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_product_changelist"))

    options = page.locator('.actions select[name="action"]').first.locator("option")
    assert options.evaluate_all("options => options.map(o => o.value)") == [
        "", "delete_selected", "deactivate",
    ]
    expect(options.and_(page.locator('[value="deactivate"]'))).to_have_text(
        "Deactivate selected products"
    )


def test_actions_admin_kit(admin_ui, admin_user, products):
    admin_ui.login(admin_user)

    page = admin_ui.list(Product)

    assert list(page.actions) == ["delete_selected", "deactivate"]
    assert page.actions["deactivate"].label == "Deactivate selected products"


def test_run_action_playwright(admin_page, live_server, products):
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_product_changelist"))
    rows = page.locator("#result_list tbody tr")
    widget = rows.filter(has=page.locator(".field-name").get_by_text("Widget", exact=True))
    bolt = rows.filter(has=page.locator(".field-name").get_by_text("Bolt", exact=True))
    widget.locator("input.action-select").check()

    actions = page.locator(".actions").first
    actions.locator('select[name="action"]').select_option("deactivate")
    actions.locator('button[name="index"]').click()

    expect(page.locator(".messagelist li.success")).to_have_text(["Deactivated 1 products."])
    expect(widget.locator('.field-is_active img[alt="False"]')).to_be_visible()
    expect(bolt.locator('.field-is_active img[alt="True"]')).to_be_visible()


def test_run_action_admin_kit(admin_ui, admin_user, products):
    admin_ui.login(admin_user)
    page = admin_ui.list(Product)
    widget = next(row for row in page.rows if row["name"].value == "Widget")
    widget.select()

    page = page.actions["deactivate"].run()

    assert page.messages.of_level("success") == ["Deactivated 1 products."]
    assert page.contains({"name": "Widget", "is_active": False})
    assert page.contains({"name": "Bolt", "is_active": True})


def test_run_action_without_selection_playwright(admin_page, live_server, products):
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_product_changelist"))

    actions = page.locator(".actions").first
    actions.locator('select[name="action"]').select_option("deactivate")
    actions.locator('button[name="index"]').click()

    expect(page.locator(".messagelist li.warning")).to_have_text([
        "Items must be selected in order to perform actions on them. No items have been changed."
    ])


def test_run_action_without_selection_admin_kit(admin_ui, admin_user, products):
    admin_ui.login(admin_user)
    page = admin_ui.list(Product)

    page = page.actions["deactivate"].run()

    assert page.messages.of_level("warning") == [
        "Items must be selected in order to perform actions on them. No items have been changed."
    ]
