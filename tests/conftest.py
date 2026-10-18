import os

# Playwright's sync API runs an event loop, and Django refuses database access while one
# is running. The `_playwright` tests need this; `admin_ui` handles it by itself.
os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "true")
