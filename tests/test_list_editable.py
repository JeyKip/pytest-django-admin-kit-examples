import datetime

import pytest
from django.urls import reverse
from playwright.sync_api import expect

from demo.shop.models import Order


@pytest.fixture
def orders(db):
    return [
        Order.objects.create(
            customer=customer, reference=reference, placed_on=datetime.date(2026, 1, 15)
        )
        for customer, reference in [("Ann", "ORD-1"), ("Bob", "ORD-2")]
    ]


def test_list_editable_read_playwright(admin_page, live_server, orders):
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_order_changelist"))

    ann = page.locator("#result_list tbody tr").filter(
        has=page.locator(".field-customer").get_by_text("Ann", exact=True)
    )
    expect(ann.locator(".field-reference input")).to_have_value("ORD-1")
    expect(ann.locator(".field-is_paid input")).not_to_be_checked()
    editable = ann.locator(':is(th, td):not(.action-checkbox):has(input:not([type="hidden"]))')
    expect(editable).to_contain_class(["field-reference", "field-is_paid"])


def test_list_editable_read_admin_kit(admin_ui, admin_user, orders):
    admin_ui.login(admin_user)
    page = admin_ui.list(Order)

    assert page.editable_columns == ["reference", "is_paid"]
    # An editable cell matches by what its control holds.
    assert page.contains({"customer": "Ann", "reference": "ORD-1", "is_paid": False})


def test_list_editable_save_playwright(admin_page, live_server, orders):
    ann, bob = orders
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_order_changelist"))

    rows = page.locator("#result_list tbody tr")
    rows.nth(0).locator(".field-reference input").fill("ORD-10")
    rows.nth(1).locator(".field-reference input").fill("ORD-20")
    rows.nth(1).locator(".field-is_paid input").check()
    with page.expect_navigation() as navigation:
        page.locator('#changelist-form input[name="_save"]').click()

    # The admin redirects after a save it accepts, here to the same URL.
    assert navigation.value.request.redirected_from is not None
    expect(page.locator(".messagelist li.success")).to_have_text(
        ["2 orders were changed successfully."]
    )
    ann.refresh_from_db()
    bob.refresh_from_db()
    assert (ann.reference, ann.is_paid) == ("ORD-10", False)
    assert (bob.reference, bob.is_paid) == ("ORD-20", True)


def test_list_editable_save_admin_kit(admin_ui, admin_user, orders):
    ann, bob = orders
    admin_ui.login(admin_user)
    page = admin_ui.list(Order)

    page.rows[0].form.fields["reference"].fill("ORD-10")
    page.rows[1].form.populate(reference="ORD-20", is_paid=True)
    result = page.save()

    assert result.success
    assert page.messages.of_level("success") == ["2 orders were changed successfully."]
    ann.refresh_from_db()
    bob.refresh_from_db()
    assert (ann.reference, ann.is_paid) == ("ORD-10", False)
    assert (bob.reference, bob.is_paid) == ("ORD-20", True)


def test_list_editable_cell_errors_playwright(admin_page, live_server, orders):
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_order_changelist"))

    rows = page.locator("#result_list tbody tr")
    rows.nth(0).locator(".field-reference input").fill("")
    with page.expect_navigation() as navigation:
        page.locator('#changelist-form input[name="_save"]').click()

    assert navigation.value.request.redirected_from is None
    expect(page.locator("p.errornote")).to_have_text("Please correct the error below.")
    expect(rows.nth(0).locator(".field-reference .errorlist li")).to_have_text(
        ["This field is required."]
    )
    expect(rows.nth(0).locator(".errorlist li")).to_have_count(1)
    expect(rows.nth(1).locator(".errorlist")).to_have_count(0)


def test_list_editable_cell_errors_admin_kit(admin_ui, admin_user, orders):
    admin_ui.login(admin_user)
    page = admin_ui.list(Order)

    page.rows[0].form.fields["reference"].fill("")
    result = page.save()

    assert not result.success
    assert page.errors.banner == "Please correct the error below."
    assert page.rows[0].form.errors.fields == {"reference": ["This field is required."]}
    assert not page.rows[1].form.errors


def test_list_editable_errors_across_rows_playwright(admin_page, live_server, orders):
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_order_changelist"))

    references = page.locator("#result_list tbody .field-reference input")
    references.nth(0).fill("ORD-9")
    references.nth(1).fill("ORD-9")
    with page.expect_navigation() as navigation:
        page.locator('#changelist-form input[name="_save"]').click()

    assert navigation.value.request.redirected_from is None
    expect(page.locator("p.errornote + ul.errorlist > li")).to_have_text(
        ["Please correct the duplicate data for reference."]
    )


def test_list_editable_errors_across_rows_admin_kit(admin_ui, admin_user, orders):
    admin_ui.login(admin_user)
    page = admin_ui.list(Order)

    for row in page.rows:
        row.form.fields["reference"].fill("ORD-9")
    result = page.save()

    assert not result.success
    assert page.errors.non_form == ["Please correct the duplicate data for reference."]
