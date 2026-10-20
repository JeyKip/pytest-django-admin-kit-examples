from django.conf import settings
from django.test import Client
from django.urls import reverse
from playwright.sync_api import expect

from demo.shop.models import Product


def test_login_playwright(page, live_server, admin_user):
    client = Client()
    client.force_login(admin_user)

    name = settings.SESSION_COOKIE_NAME
    page.context.add_cookies([
        {
          "name": name,
          "value": client.cookies[name].value,
          "url": live_server.url
        }
    ])

    url = live_server.url + reverse("admin:shop_product_changelist")
    page.goto(url)

    expect(page).to_have_url(url)
    expect(page.locator("h1")).to_have_text("Select product to change")


def test_login_admin_kit(admin_ui, admin_user):
    admin_ui.login(admin_user)

    page = admin_ui.list(Product)
    assert page.works
    assert page.title == "Select product to change"
