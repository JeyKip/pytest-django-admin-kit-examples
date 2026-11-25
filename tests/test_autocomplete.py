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
        for name in ["Widget", "Gadget"]
    ]


def test_autocomplete_playwright(admin_page, live_server, products):
    widget, gadget = products
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_bundle_add"))

    page.locator("#id_name").fill("Starter")
    page.locator(".field-main_product .select2-selection").click()
    # The options come from the server, so the box shows "Searching…" before them.
    options = page.locator(".select2-results__option")
    expect(options).to_have_text(["Gadget", "Widget"])
    options.get_by_text("Gadget", exact=True).click()
    expect(page.locator("#id_main_product")).to_have_value(str(gadget.pk))
    expect(page.locator("#id_main_product option:checked")).to_have_text("Gadget")

    page.locator('input[name="_save"]').click()

    expect(page).to_have_url(live_server.url + reverse("admin:shop_bundle_changelist"))
    assert Bundle.objects.get().main_product == gadget


def test_autocomplete_admin_kit(admin_ui, admin_user, products):
    widget, gadget = products
    admin_ui.login(admin_user)
    page = admin_ui.create(Bundle)

    field = page.fields["main_product"]
    # The first choice is the blank one.
    assert [choice.label for choice in field.choices[1:]] == ["Gadget", "Widget"]

    page.populate(name="Starter", main_product=gadget)
    assert field.value == (str(gadget.pk), "Gadget")

    result = page.save()

    assert result.success
    assert result.redirected_to_list(Bundle)
    assert Bundle.objects.get().main_product == gadget
