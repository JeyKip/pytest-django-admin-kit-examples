# pytest-django-admin-kit-examples

Side-by-side Django admin tests in pytest-playwright and pytest-django-admin-kit.

This repository holds runnable examples of
[pytest-django-admin-kit](https://github.com/JeyKip/pytest-django-admin-kit). Each test is
written twice against the same admin: once with plain
[pytest-playwright](https://github.com/microsoft/playwright-pytest), and once with
pytest-django-admin-kit. Comparing the two shows what the package does for you.

## Layout

Tests are grouped by feature, one module per feature, with both versions of each test side by
side:

```
tests/
    test_changelist_contains.py    # test_..._playwright and test_..._admin_kit
    test_create_form_populate.py
    ...
```

A test ending in `_playwright` uses only pytest-playwright and pytest-django. A test ending in
`_admin_kit` uses the `admin_ui` fixture from pytest-django-admin-kit.

## The demo project

`demo/` is a small Django project with one app, `shop`, whose admin registers four models:

- `Category`: a name.
- `Product`: a name, a unique SKU, a price, an active flag, a release date and an optional
  category.
- `Bundle`: a name, a manual to upload, and products and categories chosen through
  `filter_horizontal`, `autocomplete_fields` and `raw_id_fields`.
- `Order`: a customer, a unique reference, a date and a paid flag, with its lines in a tabular
  inline and its deliveries in a collapsed stacked one.

The admin is Django's own, mounted at `/admin/`. The product changelist adds a search by name
and SKU, a filter on the active flag, and a "Deactivate selected products" action.
The order changelist edits the reference and the paid flag in place and drills down by date.

## Running the tests

You need [uv](https://docs.astral.sh/uv/) and Python 3.12 or newer (uv can fetch it for you).

```bash
uv sync
uv run playwright install chromium
uv run pytest
```

To watch the browser while the tests run:

```bash
uv run pytest --headed --slowmo 500
```

To look at the admin yourself:

```bash
uv run manage.py migrate
uv run manage.py createsuperuser
uv run manage.py runserver
```

Then open http://localhost:8000/admin/.
