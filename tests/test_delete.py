import datetime

import pytest

from demo.shop.models import Category, Product


@pytest.fixture
def tools(db):
    return Category.objects.create(name="Tools")


@pytest.fixture
def product(tools):
    return Product.objects.create(
        name="Widget", sku="WIDGET-1", price="19.99", category=tools,
        released_on=datetime.date(2026, 10, 20),
    )


def test_delete_page_admin_kit(admin_ui, admin_user, product):
    admin_ui.login(admin_user)

    page = admin_ui.delete(product)

    assert page.works
    assert page.can_confirm_deleting
    assert page.deletions == ["Product: Widget"]
    assert page.deletion_counts == {"Products": 1}


def test_confirm_deleting_admin_kit(admin_ui, admin_user, product):
    admin_ui.login(admin_user)
    page = admin_ui.delete(product)

    result = page.confirm_deleting()

    assert result.success
    assert result.redirected_to_list(Product)
    assert result.page.count == 0


def test_delete_blocked_admin_kit(admin_ui, admin_user, product, tools):
    admin_ui.login(admin_user)

    # The product protects its category, so the admin won't delete the category.
    page = admin_ui.delete(tools)

    assert page.works
    assert not page.can_confirm_deleting
    assert page.blockers == ["Product: Widget"]
    assert page.deletions == []
