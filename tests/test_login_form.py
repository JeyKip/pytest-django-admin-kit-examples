from django.urls import reverse
from playwright.sync_api import expect

# pytest-django's `admin_user` is created with the password "password".


def test_login_form_playwright(page, live_server, admin_user):
    page.goto(live_server.url + reverse("admin:login"))
    page.locator('input[name="username"]').fill(admin_user.username)
    page.locator('input[name="password"]').fill("password")
    page.locator('input[type="submit"]').click()

    expect(page).to_have_url(live_server.url + reverse("admin:index"))
    expect(page.locator("h1")).to_have_text("Site administration")


def test_login_form_admin_kit(admin_ui, admin_user):
    admin_ui.login(admin_user, password="password")

    page = admin_ui.index()
    assert page.works
    assert page.title == "Site administration"

