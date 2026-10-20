import datetime

import pytest

from demo.shop.models import Category, Product


@pytest.fixture
def tools(db):
    return Category.objects.create(name="Tools")


@pytest.fixture
def product(tools):
    return Product.objects.create(
        name="Widget", sku="SKU-1", price="9.99", is_active=True, category=tools,
        released_on=datetime.date(2026, 1, 15),
    )


def test_create_form_fields_admin_kit(admin_ui, admin_user):
    admin_ui.login(admin_user)
    page = admin_ui.create(Product)

    assert list(page.fields) == [
        "name",
        "sku",
        "price",
        "is_active",
        "released_on",
        "category",
    ]
    assert "name" in page.fields
    assert "category" in page.fields

    assert page.fields["name"].label == "Name"
    assert page.fields["name"].required
    assert page.fields["name"].editable

    assert page.fields["category"].label == "Category"
    assert not page.fields["category"].required
    assert page.fields["category"].editable

    assert page.required_fields == {"name", "sku", "price", "released_on"}
    assert page.optional_fields == {"is_active", "category"}


def test_edit_form_values_admin_kit(admin_ui, admin_user, product, tools):
    admin_ui.login(admin_user)
    page = admin_ui.edit(product)

    assert page.fields["name"].value == "Widget"
    assert page.fields["is_active"].value is True
    assert page.fields["category"].value == (str(tools.pk), "Tools")
    assert page.fields["category"].value.label == "Tools"

    assert page.fields["category"].choices == [
        ("", "- Select an option -"),
        (str(tools.pk), "Tools"),
    ]
