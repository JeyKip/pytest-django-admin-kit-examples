import re

import pytest
from django.core.files.base import ContentFile
from django.urls import reverse
from playwright.sync_api import expect

from demo.shop.models import Bundle


@pytest.fixture(autouse=True)
def media_root(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "media"


@pytest.fixture
def manual(tmp_path):
    path = tmp_path / "manual.txt"
    path.write_text("Read me first.")
    return path


@pytest.fixture
def bundle(db):
    return Bundle.objects.create(
        name="Starter", manual=ContentFile("Read me first.", name="manual.txt")
    )


def test_file_read_playwright(admin_page, live_server, bundle):
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_bundle_change", args=[bundle.pk]))

    link = page.locator(".field-manual p.file-upload > a")
    expect(link).to_have_text("manuals/manual.txt")
    expect(link).to_have_attribute("href", "/media/manuals/manual.txt")


def test_file_read_admin_kit(admin_ui, admin_user, bundle):
    admin_ui.login(admin_user)
    page = admin_ui.edit(bundle)

    assert page.fields["manual"].value.name == "manuals/manual.txt"
    assert page.fields["manual"].value.href.path == "/media/manuals/manual.txt"


def test_file_fill_playwright(admin_page, live_server, manual):
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_bundle_add"))

    page.locator("#id_name").fill("Starter")
    page.locator("#id_manual").set_input_files(manual)
    expect(page.locator("#id_manual")).to_have_value(re.compile(r"\\manual\.txt$"))

    page.locator('input[name="_save"]').click()

    expect(page).to_have_url(live_server.url + reverse("admin:shop_bundle_changelist"))
    assert Bundle.objects.get().manual.read() == b"Read me first."


def test_file_fill_admin_kit(admin_ui, admin_user, manual):
    admin_ui.login(admin_user)
    page = admin_ui.create(Bundle)

    page.populate(name="Starter", manual=manual)
    assert page.fields["manual"].value == ("manual.txt", None)

    result = page.save()

    assert result.success
    assert result.redirected_to_list(Bundle)
    assert Bundle.objects.get().manual.read() == b"Read me first."


def test_file_clear_playwright(admin_page, live_server, bundle):
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_bundle_change", args=[bundle.pk]))

    page.locator('input[name="manual-clear"]').check()
    expect(page.locator('input[name="manual-clear"]')).to_be_checked()

    page.locator('input[name="_save"]').click()

    expect(page).to_have_url(live_server.url + reverse("admin:shop_bundle_changelist"))
    bundle.refresh_from_db()
    assert not bundle.manual


def test_file_clear_admin_kit(admin_ui, admin_user, bundle):
    admin_ui.login(admin_user)
    page = admin_ui.edit(bundle)

    page.fields["manual"].fill(None)
    assert page.fields["manual"].value is None

    result = page.save()

    assert result.success
    assert result.redirected_to_list(Bundle)
    bundle.refresh_from_db()
    assert not bundle.manual


def test_file_fill_from_django_file_playwright(admin_page, live_server, bundle):
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_bundle_add"))

    page.locator("#id_name").fill("Copy")
    page.locator("#id_manual").set_input_files({
        "name": "manual.txt",
        "mimeType": "text/plain",
        "buffer": bundle.manual.read(),
    })
    expect(page.locator("#id_manual")).to_have_value(re.compile(r"\\manual\.txt$"))

    page.locator('input[name="_save"]').click()

    expect(page).to_have_url(live_server.url + reverse("admin:shop_bundle_changelist"))
    copy = Bundle.objects.get(name="Copy")
    assert copy.manual.name != bundle.manual.name
    assert copy.manual.read() == b"Read me first."


def test_file_fill_from_django_file_admin_kit(admin_ui, admin_user, bundle):
    admin_ui.login(admin_user)
    page = admin_ui.create(Bundle)

    page.populate(name="Copy", manual=bundle.manual)
    assert page.fields["manual"].value == ("manual.txt", None)

    result = page.save()

    assert result.success
    assert result.redirected_to_list(Bundle)
    copy = Bundle.objects.get(name="Copy")
    assert copy.manual.name != bundle.manual.name
    assert copy.manual.read() == b"Read me first."
