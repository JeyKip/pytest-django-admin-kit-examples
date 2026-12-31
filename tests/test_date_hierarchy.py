import datetime
import re

import pytest
from django.urls import reverse
from playwright.sync_api import expect

from demo.shop.models import Order


@pytest.fixture
def orders(db):
    for reference, placed_on in [
        ("ORD-1", datetime.date(2025, 12, 20)),
        ("ORD-2", datetime.date(2026, 1, 15)),
        ("ORD-3", datetime.date(2026, 3, 1)),
        ("ORD-4", datetime.date(2026, 3, 17)),
    ]:
        Order.objects.create(customer="Ann", reference=reference, placed_on=placed_on)


def test_date_hierarchy_playwright(admin_page, live_server, orders):
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_order_changelist"))

    dates = page.locator("#changelist .toplinks")
    choices = dates.locator("a:not(.date-back)")
    # The links name the field the bar narrows the records by.
    expect(choices.first).to_have_attribute("href", re.compile(r"\?placed_on__year=2025$"))
    expect(choices).to_have_text(["2025", "2026"])
    expect(dates.locator("a.date-back")).to_have_count(0)

    choices.get_by_text("2026", exact=True).click()
    expect(choices).to_have_text(["January 2026", "March 2026"])
    expect(page.locator("#result_list tbody tr")).to_have_count(3)

    choices.get_by_text("March 2026", exact=True).click()
    expect(choices).to_have_text(["March 1", "March 17"])
    expect(page.locator("#result_list tbody tr")).to_have_count(2)

    dates.locator("a.date-back").click()
    expect(choices).to_have_text(["January 2026", "March 2026"])
    expect(page.locator("#result_list tbody tr")).to_have_count(3)


def test_date_hierarchy_admin_kit(admin_ui, admin_user, orders):
    admin_ui.login(admin_user)
    page = admin_ui.list(Order)

    dates = page.date_hierarchy
    assert dates.field == "placed_on"
    assert dates.choices == ["2025", "2026"]
    assert not dates.can_go_back

    dates.drill_down("2026")
    assert dates.choices == ["January 2026", "March 2026"]
    assert len(page.rows) == 3

    dates.drill_down("March 2026")
    assert dates.choices == ["March 1", "March 17"]
    assert len(page.rows) == 2

    dates.back()
    assert dates.choices == ["January 2026", "March 2026"]
    assert len(page.rows) == 3
