import datetime

import pytest
from django.urls import reverse
from playwright.sync_api import expect

from demo.shop.models import Bundle, Product


@pytest.fixture
def products(db):
    return [
        Product.objects.create(
            name=name, sku=name, price="9.99", is_active=False,
            released_on=datetime.date(2026, 1, 15),
        )
        for name in ["Widget", "Gadget", "Bolt"]
    ]


def test_filter_horizontal_playwright(admin_page, live_server, products):
    widget, gadget, bolt = products
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_bundle_add"))

    available = page.locator("#id_products_from option")
    chosen = page.locator("#id_products_to option")
    expect(available).to_have_text(["Bolt", "Gadget", "Widget"])
    expect(chosen).to_have_count(0)

    page.locator("#id_name").fill("Starter")
    available.get_by_text("Bolt", exact=True).dblclick()
    available.get_by_text("Widget", exact=True).dblclick()
    expect(chosen).to_have_text(["Bolt", "Widget"])
    expect(available).to_have_text(["Gadget"])

    page.locator('input[name="_save"]').click()

    expect(page).to_have_url(live_server.url + reverse("admin:shop_bundle_changelist"))
    assert set(Bundle.objects.get().products.all()) == {widget, bolt}


def test_filter_horizontal_admin_kit(admin_ui, admin_user, products):
    widget, gadget, bolt = products
    admin_ui.login(admin_user)
    page = admin_ui.create(Bundle)

    field = page.fields["products"]
    assert [choice.label for choice in field.choices] == ["Bolt", "Gadget", "Widget"]
    assert field.value == []

    page.populate(name="Starter", products=[bolt, widget])
    assert [choice.label for choice in field.value] == ["Bolt", "Widget"]
    # The available choices come first, then the chosen ones.
    assert [choice.label for choice in field.choices] == ["Gadget", "Bolt", "Widget"]

    result = page.save()

    assert result.success
    assert result.redirected_to_list(Bundle)
    assert set(Bundle.objects.get().products.all()) == {widget, bolt}
