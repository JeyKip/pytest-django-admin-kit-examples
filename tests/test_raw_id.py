import pytest
from django.urls import reverse
from playwright.sync_api import expect

from demo.shop.models import Bundle, Category


@pytest.fixture
def categories(db):
    return [Category.objects.create(name=name) for name in ["Tools", "Garden", "Toys"]]


def test_raw_id_playwright(admin_page, live_server, categories):
    tools, garden, toys = categories
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_bundle_add"))

    page.locator("#id_name").fill("Starter")
    page.locator("#id_category").fill(str(tools.pk))
    page.locator("#id_other_categories").fill(f"{garden.pk},{toys.pk}")
    expect(page.locator("#id_category")).to_have_value(str(tools.pk))
    expect(page.locator("#id_other_categories")).to_have_value(f"{garden.pk},{toys.pk}")

    page.locator('input[name="_save"]').click()

    expect(page).to_have_url(live_server.url + reverse("admin:shop_bundle_changelist"))
    bundle = Bundle.objects.get()
    assert bundle.category == tools
    assert set(bundle.other_categories.all()) == {garden, toys}


def test_raw_id_admin_kit(admin_ui, admin_user, categories):
    tools, garden, toys = categories
    admin_ui.login(admin_user)
    page = admin_ui.create(Bundle)

    page.populate(name="Starter", category=tools, other_categories=[garden, toys])
    assert page.fields["category"].value == str(tools.pk)
    assert page.fields["other_categories"].value == f"{garden.pk},{toys.pk}"

    result = page.save()

    assert result.success
    assert result.redirected_to_list(Bundle)
    bundle = Bundle.objects.get()
    assert bundle.category == tools
    assert set(bundle.other_categories.all()) == {garden, toys}


def test_choose_related_playwright(admin_page, live_server, categories):
    tools, garden, toys = categories
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_bundle_add"))

    with page.expect_popup() as popup_info:
        page.locator("#lookup_id_category").click()
    popup = popup_info.value
    expect(popup.locator("#result_list tbody tr")).to_have_count(3)
    with popup.expect_event("close"):
        popup.locator("#result_list").get_by_role("link", name="Garden", exact=True).click()

    expect(page.locator("#id_category")).to_have_value(str(garden.pk))


def test_choose_related_admin_kit(admin_ui, admin_user, categories):
    tools, garden, toys = categories
    admin_ui.login(admin_user)
    page = admin_ui.create(Bundle)

    popup = page.fields["category"].choose_related()
    assert len(popup.rows) == 3
    row = next(row for row in popup.rows if row["name"].value == "Garden")
    row.choose()

    assert page.fields["category"].value == str(garden.pk)
