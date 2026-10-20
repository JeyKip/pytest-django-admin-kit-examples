import datetime

import pytest
from django_admin_kit.pages import PagePopulationMode

from demo.shop.models import Category, Product


@pytest.fixture
def tools(db):
    return Category.objects.create(name="Tools")


@pytest.fixture
def data(tools):
    return {
        "name": "Widget",
        "sku": "WIDGET-1",
        "price": "19.99",
        "released_on": "2026-10-20",
        "is_active": False,
        "category": tools,
    }


def test_fill_admin_kit(admin_ui, admin_user, tools):
    admin_ui.login(admin_user)
    page = admin_ui.create(Product)

    page.fields["name"].fill("Widget")
    page.fields["sku"].fill("WIDGET-1")
    page.fields["price"].fill("19.99")
    page.fields["released_on"].fill("2026-10-20")
    page.fields["is_active"].fill(False)
    page.fields["category"].fill(tools)

    assert page.fields["name"].value == "Widget"
    assert page.fields["sku"].value == "WIDGET-1"
    assert page.fields["price"].value == "19.99"
    assert page.fields["released_on"].value == "2026-10-20"
    assert page.fields["is_active"].value is False
    assert page.fields["category"].value == (str(tools.pk), "Tools")


def test_populate_from_dict_admin_kit(admin_ui, admin_user, data, tools):
    admin_ui.login(admin_user)
    page = admin_ui.create(Product)

    page.populate(data)

    assert page.fields["name"].value == "Widget"
    assert page.fields["sku"].value == "WIDGET-1"
    assert page.fields["price"].value == "19.99"
    assert page.fields["released_on"].value == "2026-10-20"
    assert page.fields["is_active"].value is False
    assert page.fields["category"].value == (str(tools.pk), "Tools")


def test_populate_from_keywords_admin_kit(admin_ui, admin_user, tools):
    admin_ui.login(admin_user)
    page = admin_ui.create(Product)

    page.populate(
        name="Widget",
        sku="WIDGET-1",
        price="19.99",
        released_on="2026-10-20",
        is_active=False,
        category=tools,
    )

    assert page.fields["name"].value == "Widget"
    assert page.fields["sku"].value == "WIDGET-1"
    assert page.fields["price"].value == "19.99"
    assert page.fields["released_on"].value == "2026-10-20"
    assert page.fields["is_active"].value is False
    assert page.fields["category"].value == (str(tools.pk), "Tools")


def test_populate_from_model_instance_admin_kit(admin_ui, admin_user, tools):
    product = Product.objects.create(
        name="Gadget",
        sku="GADGET-1",
        price="24.50",
        is_active=False,
        category=tools,
        released_on=datetime.date(2026, 3, 1),
    )
    admin_ui.login(admin_user)
    page = admin_ui.create(Product)

    page.populate(product)

    assert page.fields["name"].value == "Gadget"
    assert page.fields["sku"].value == "GADGET-1"
    assert page.fields["price"].value == "24.50"
    assert page.fields["released_on"].value == "2026-03-01"
    assert page.fields["is_active"].value is False
    assert page.fields["category"].value == (str(tools.pk), "Tools")


def test_populate_required_fields_admin_kit(admin_ui, admin_user, data):
    admin_ui.login(admin_user)
    page = admin_ui.create(Product)

    page.populate(data, PagePopulationMode.REQUIRED)

    assert page.fields["name"].value == "Widget"
    assert page.fields["sku"].value == "WIDGET-1"
    assert page.fields["price"].value == "19.99"
    assert page.fields["released_on"].value == "2026-10-20"
    # Optional fields stay as the admin rendered them.
    assert page.fields["is_active"].value is True
    assert page.fields["category"].value == ("", "- Select an option -")


def test_populate_optional_fields_admin_kit(admin_ui, admin_user, data, tools):
    admin_ui.login(admin_user)
    page = admin_ui.create(Product)

    page.populate(data, PagePopulationMode.OPTIONAL)

    assert page.fields["is_active"].value is False
    assert page.fields["category"].value == (str(tools.pk), "Tools")
    # Required fields stay as the admin rendered them.
    assert page.fields["name"].value == ""
    assert page.fields["sku"].value == ""
    assert page.fields["price"].value == ""
    assert page.fields["released_on"].value == ""
