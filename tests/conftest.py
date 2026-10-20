import os

import pytest
from django.conf import settings
from django.test import Client

# Playwright's sync API runs an event loop, and Django refuses database access while one
# is running. The `_playwright` tests need this; `admin_ui` handles it by itself.
os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "true")


@pytest.fixture
def admin_page(page, live_server, admin_user):
    """A Playwright page logged in as `admin_user`, for the `_playwright` tests."""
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
    return page
