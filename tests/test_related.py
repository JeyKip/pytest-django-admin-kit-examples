import pytest
from django.urls import reverse
from playwright.sync_api import expect

from demo.shop.models import Category, Product


@pytest.fixture
def tools(db):
    return Category.objects.create(name="Tools")


def test_add_related_playwright(admin_page, live_server):
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_product_add"))

    with page.expect_popup() as popup_info:
        page.locator("#add_id_category").click()
    popup = popup_info.value
    popup.locator("#id_name").fill("Tools")
    with popup.expect_event("close"):
        popup.locator('input[name="_save"]').click()

    tools = Category.objects.get()
    expect(page.locator("#id_category")).to_have_value(str(tools.pk))
    expect(page.locator("#id_category option:checked")).to_have_text("Tools")


def test_add_related_admin_kit(admin_ui, admin_user):
    admin_ui.login(admin_user)
    page = admin_ui.create(Product)

    popup = page.fields["category"].add_related()
    popup.populate(name="Tools")
    result = popup.save()

    assert result.success
    tools = Category.objects.get()
    assert page.fields["category"].value == (str(tools.pk), "Tools")


def test_change_related_playwright(admin_page, live_server, tools):
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_product_add"))
    page.locator("#id_category").select_option(str(tools.pk))

    with page.expect_popup() as popup_info:
        page.locator("#change_id_category").click()
    popup = popup_info.value
    expect(popup.locator("#id_name")).to_have_value("Tools")
    popup.locator("#id_name").fill("Hand tools")
    with popup.expect_event("close"):
        popup.locator('input[name="_save"]').click()

    expect(page.locator("#id_category")).to_have_value(str(tools.pk))
    expect(page.locator("#id_category option:checked")).to_have_text("Hand tools")
    tools.refresh_from_db()
    assert tools.name == "Hand tools"


def test_change_related_admin_kit(admin_ui, admin_user, tools):
    admin_ui.login(admin_user)
    page = admin_ui.create(Product)
    page.fields["category"].fill(tools)

    popup = page.fields["category"].change_related()
    assert popup.fields["name"].value == "Tools"
    popup.populate(name="Hand tools")
    result = popup.save()

    assert result.success
    assert page.fields["category"].value == (str(tools.pk), "Hand tools")
    tools.refresh_from_db()
    assert tools.name == "Hand tools"
