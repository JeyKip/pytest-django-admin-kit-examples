import datetime

import pytest
from django.urls import reverse
from django_admin_kit.matching import ANY, ANY_ROW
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
        name="Gadget", sku="SKU-2", price="24.50", is_active=False,
        released_on=datetime.date(2026, 3, 1),
    )
    Product.objects.create(
        name="Bolt", sku="SKU-3", price="0.50", category=tools,
        released_on=datetime.date(2026, 2, 1),
    )


def test_changelist_playwright(admin_page, live_server, products):
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_product_changelist"))

    headers = page.locator("#result_list thead th:not(.action-checkbox-column)")
    expect(headers.locator("div.text")).to_have_text(
        ["Name", "Sku", "Price", "Is active", "Released on", "Category"]
    )
    expect(headers).to_contain_class([
        "column-name",
        "column-sku",
        "column-price",
        "column-is_active",
        "column-released_on",
        "column-category",
    ])

    row = (
        page.locator("#result_list tbody tr")
        .filter(has=page.locator(".field-name").get_by_text("Widget", exact=True))
        .filter(has=page.locator(".field-sku").get_by_text("SKU-1", exact=True))
        .filter(has=page.locator(".field-price").get_by_text("9.99", exact=True))
        .filter(has=page.locator('.field-is_active img[alt="True"]'))
        .filter(has=page.locator(".field-released_on").get_by_text("Jan. 15, 2026", exact=True))
        .filter(has=page.locator(".field-category").get_by_text("Tools", exact=True))
    )
    expect(row.first).to_be_visible()


def test_changelist_admin_kit(admin_ui, admin_user, products):
    admin_ui.login(admin_user)
    page = admin_ui.list(Product)

    assert page.headers == ["Name", "Sku", "Price", "Is active", "Released on", "Category"]
    assert page.columns == ["name", "sku", "price", "is_active", "released_on", "category"]

    assert page.contains({
        "name": "Widget",
        "sku": "SKU-1",
        "price": "9.99",
        "is_active": True,
        "released_on": "Jan. 15, 2026",
        "category": "Tools",
    })


def test_changelist_match_admin_kit(admin_ui, admin_user, products):
    admin_ui.login(admin_user)
    page = admin_ui.list(Product)

    assert page.match([
        ("Bolt", "SKU-3", "0.50", True, "Feb. 1, 2026", ANY),
        ANY_ROW,
        {
            "name": "Widget",
            "price": lambda row, cell: cell.value.endswith(".99"),
        },
    ])


def test_changelist_search_playwright(admin_page, live_server, products):
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_product_changelist"))

    page.locator("#searchbar").fill("SKU-2")
    page.locator('#changelist-search input[type="submit"]').click()

    expect(page.locator("#searchbar")).to_have_value("SKU-2")
    expect(page.locator("#result_list tbody tr")).to_have_count(1)
    expect(page.locator("#result_list tbody .field-name")).to_have_text(["Gadget"])


def test_changelist_search_admin_kit(admin_ui, admin_user, products):
    admin_ui.login(admin_user)
    page = admin_ui.list(Product)

    page.search("SKU-2")

    assert page.search_term == "SKU-2"
    assert page.count == 1
    assert page.contains({"name": "Gadget"})


def test_changelist_filter_playwright(admin_page, live_server, products):
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_product_changelist"))

    filter_ = page.locator('#changelist-filter [data-filter-title="is active"]')
    filter_.get_by_role("link", name="No", exact=True).click()

    expect(filter_.locator("li.selected")).to_have_text("No")
    expect(page.locator("#result_list tbody tr")).to_have_count(1)
    expect(page.locator("#result_list tbody .field-name")).to_have_text(["Gadget"])


def test_changelist_filter_admin_kit(admin_ui, admin_user, products):
    admin_ui.login(admin_user)
    page = admin_ui.list(Product)

    page.filters["is_active"].apply("No")

    assert page.filters["is_active"].selected == "No"
    assert page.count == 1
    assert page.contains({"name": "Gadget"})


def test_changelist_sort_playwright(admin_page, live_server, products):
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_product_changelist"))

    # The first click sorts ascending, the second one turns it around.
    header = page.locator("#result_list thead th.column-price")
    header.locator("div.text a").click()
    expect(header).to_contain_class("ascending")
    header.locator("div.text a").click()

    expect(header).to_contain_class("descending")
    expect(page.locator("#result_list tbody .field-name")).to_have_text(
        ["Gadget", "Widget", "Bolt"]
    )


def test_changelist_sort_admin_kit(admin_ui, admin_user, products):
    admin_ui.login(admin_user)
    page = admin_ui.list(Product)

    page.sort("-price")

    assert page.sorted_columns == ["-price"]
    assert [row["name"].value for row in page.rows] == ["Gadget", "Widget", "Bolt"]
