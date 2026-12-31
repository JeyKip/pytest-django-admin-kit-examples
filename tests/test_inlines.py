import datetime

import pytest
from django.urls import reverse
from playwright.sync_api import expect

from demo.shop.models import Category, Delivery, Order, OrderLine, Product


@pytest.fixture
def products(db):
    tools = Category.objects.create(name="Tools")
    return [
        Product.objects.create(
            name=name, sku=name, price="9.99", category=tools,
            released_on=datetime.date(2026, 1, 15),
        )
        for name in ["Widget", "Gadget", "Bolt"]
    ]


@pytest.fixture
def order(products):
    widget, gadget, _ = products
    order = Order.objects.create(
        customer="Ann", reference="ORD-1", placed_on=datetime.date(2026, 3, 1)
    )
    order.lines.create(product=widget, quantity=2)
    order.lines.create(product=gadget, quantity=5)
    return order


def test_inline_read_playwright(admin_page, live_server, order):
    widget_line, gadget_line = order.lines.order_by("pk")
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_order_change", args=[order.pk]))

    inlines = page.locator(".inline-group")
    assert inlines.evaluate_all("inlines => inlines.map(i => i.id)") == [
        "lines-group", "deliveries-group",
    ]

    # The last row is the hidden template new lines are copied from.
    expect(page.locator("#lines-group tr.form-row:not(.empty-form)")).to_have_count(3)
    expect(page.locator("#id_lines-TOTAL_FORMS")).to_have_value("3")
    expect(page.locator("#id_lines-INITIAL_FORMS")).to_have_value("2")
    expect(page.locator("#id_lines-MAX_NUM_FORMS")).to_have_value("3")
    expect(page.locator("#id_lines-0-id")).to_have_value(str(widget_line.pk))
    expect(page.locator("#id_lines-1-id")).to_have_value(str(gadget_line.pk))
    expect(page.locator("#id_lines-2-id")).to_have_value("")

    columns = page.locator('#lines-group thead th[class*="column-"]')
    expect(columns.and_(page.locator(".required"))).to_contain_class(
        ["column-product", "column-quantity"]
    )
    expect(columns.and_(page.locator(":not(.required)"))).to_contain_class(["column-note"])
    expect(page.locator("#id_lines-0-product")).to_have_value(str(widget_line.product.pk))
    expect(page.locator("#id_lines-0-product option:checked")).to_have_text("Widget")
    expect(page.locator("#id_lines-0-quantity")).to_have_value("2")
    expect(page.locator("#id_lines-0-quantity")).to_have_attribute("name", "lines-0-quantity")


def test_inline_read_admin_kit(admin_ui, admin_user, order):
    widget_line, gadget_line = order.lines.order_by("pk")
    admin_ui.login(admin_user)
    page = admin_ui.edit(order)

    assert list(page.inlines) == ["lines", "deliveries"]

    lines = page.inlines["lines"]
    assert [form.object for form in lines.forms] == [widget_line, gadget_line, None]
    assert lines.total_forms == 3
    assert lines.initial_forms == 2
    assert lines.max_forms == 3

    line = lines.forms[0]
    assert line.required_fields == {"product", "quantity"}
    assert line.optional_fields == {"note"}
    assert line.fields["product"].value == (str(widget_line.product.pk), "Widget")
    assert line.fields["quantity"].value == "2"
    assert line.fields["quantity"].html_name == "lines-0-quantity"


def test_inline_add_playwright(admin_page, live_server, products):
    widget, gadget, _ = products
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_order_add"))
    page.locator("#id_customer").fill("Ann")
    page.locator("#id_reference").fill("ORD-1")
    page.locator("#id_placed_on").fill("2026-03-01")

    page.locator("#id_lines-0-product").select_option(str(widget.pk))
    page.locator("#id_lines-0-quantity").fill("3")

    add_link = page.locator("#lines-group .add-row a")
    add_link.click()
    page.locator("#id_lines-1-product").select_option(str(gadget.pk))

    # The third line is the last one allowed. Left empty, it is not saved.
    add_link.click()
    expect(add_link).to_be_hidden()

    page.locator('input[name="_save"]').click()

    expect(page).to_have_url(live_server.url + reverse("admin:shop_order_changelist"))
    lines = Order.objects.get().lines.order_by("pk")
    assert [(line.product, line.quantity) for line in lines] == [(widget, 3), (gadget, 1)]


def test_inline_add_admin_kit(admin_ui, admin_user, products):
    widget, gadget, _ = products
    admin_ui.login(admin_user)
    page = admin_ui.create(Order)
    page.populate(customer="Ann", reference="ORD-1", placed_on="2026-03-01")

    lines = page.inlines["lines"]
    lines.forms[0].populate(product=widget, quantity=3)
    lines.add().populate(product=gadget)

    # The third line is the last one allowed. Left empty, it is not saved.
    lines.add()
    assert not lines.can_add

    result = page.save()

    assert result.success
    assert result.redirected_to_list(Order)
    lines = Order.objects.get().lines.order_by("pk")
    assert [(line.product, line.quantity) for line in lines] == [(widget, 3), (gadget, 1)]


def test_inline_change_and_delete_playwright(admin_page, live_server, order, products):
    widget, _, bolt = products
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_order_change", args=[order.pk]))

    page.locator("#id_lines-0-quantity").fill("4")
    page.locator("#id_lines-1-DELETE").check()
    expect(page.locator("#id_lines-1-DELETE")).to_be_checked()
    expect(page.locator("#id_lines-2-DELETE")).to_have_count(0)
    page.locator("#id_lines-2-product").select_option(str(bolt.pk))
    page.locator('input[name="_save"]').click()

    expect(page).to_have_url(live_server.url + reverse("admin:shop_order_changelist"))
    lines = order.lines.order_by("pk")
    assert [(line.product, line.quantity) for line in lines] == [(widget, 4), (bolt, 1)]


def test_inline_change_and_delete_admin_kit(admin_ui, admin_user, order, products):
    widget, _, bolt = products
    admin_ui.login(admin_user)
    page = admin_ui.edit(order)
    changed, deleted, added = page.inlines["lines"].forms

    changed.populate(quantity=4)
    deleted.mark_for_deletion()
    assert deleted.marked_for_deletion
    assert not added.can_delete
    added.populate(OrderLine(product=bolt))
    result = page.save()

    assert result.success
    assert result.redirected_to_list(Order)
    lines = order.lines.order_by("pk")
    assert [(line.product, line.quantity) for line in lines] == [(widget, 4), (bolt, 1)]


def test_inline_form_errors_playwright(admin_page, live_server, order):
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_order_change", args=[order.pk]))

    page.locator("#id_lines-0-quantity").fill("11")
    page.locator("#id_lines-1-quantity").fill("")
    page.locator('input[name="_save"]').click()

    expect(page.locator("p.errornote")).to_have_text("Please correct the errors below.")
    # The errors of a line as a whole are in a row of their own above it.
    expect(page.locator("#lines-group tr.row-form-errors:has(+ #lines-0) li")).to_have_text(
        ["A line of more than 10 needs a note."]
    )
    expect(page.locator("#lines-1 .field-quantity .errorlist li")).to_have_text(
        ["This field is required."]
    )
    expect(page.locator("#lines-1 .errorlist li")).to_have_count(1)
    expect(page).to_have_url(
        live_server.url + reverse("admin:shop_order_change", args=[order.pk])
    )


def test_inline_form_errors_admin_kit(admin_ui, admin_user, order):
    admin_ui.login(admin_user)
    page = admin_ui.edit(order)
    lines = page.inlines["lines"]

    lines.forms[0].populate(quantity=11)
    lines.forms[1].populate(quantity="")
    result = page.save()

    assert not result.success
    assert page.errors.banner == "Please correct the errors below."
    assert lines.forms[0].errors.non_field == ["A line of more than 10 needs a note."]
    assert lines.forms[1].errors.fields == {"quantity": ["This field is required."]}


def test_inline_errors_across_forms_playwright(admin_page, live_server, order, products):
    _, _, bolt = products
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_order_change", args=[order.pk]))

    page.locator("#id_lines-0-product").select_option(str(bolt.pk))
    page.locator("#id_lines-1-product").select_option(str(bolt.pk))
    page.locator('input[name="_save"]').click()

    expect(page.locator("#lines-group fieldset > ul.errorlist > li")).to_have_text(
        ["Please correct the duplicate data for product."]
    )
    expect(page).to_have_url(
        live_server.url + reverse("admin:shop_order_change", args=[order.pk])
    )


def test_inline_errors_across_forms_admin_kit(admin_ui, admin_user, order, products):
    _, _, bolt = products
    admin_ui.login(admin_user)
    page = admin_ui.edit(order)
    lines = page.inlines["lines"]

    lines.forms[0].populate(product=bolt)
    lines.forms[1].populate(product=bolt)
    result = page.save()

    assert not result.success
    assert lines.errors == ["Please correct the duplicate data for product."]


# The deliveries are collapsed, and `delivered_at` is read and filled by the project's own
# `SplitDateTimeWidget`, which finds its inputs by `field.html_name`.
def test_collapsed_inline_playwright(admin_page, live_server, order):
    page = admin_page
    page.goto(live_server.url + reverse("admin:shop_order_change", args=[order.pk]))

    deliveries = page.locator("#deliveries-group")
    deliveries.locator("summary").click()
    deliveries.locator(".add-row a").click()
    page.locator("#id_deliveries-0-address").fill("1 Main Street")
    page.locator("#id_deliveries-0-delivered_at_0").fill("2026-03-05")
    page.locator("#id_deliveries-0-delivered_at_1").fill("10:30:00")
    expect(page.locator("#id_deliveries-0-delivered_at_0")).to_have_value("2026-03-05")
    expect(page.locator("#id_deliveries-0-delivered_at_1")).to_have_value("10:30:00")
    page.locator('input[name="_save"]').click()

    expect(page).to_have_url(live_server.url + reverse("admin:shop_order_changelist"))
    delivery = Delivery.objects.get(order=order)
    assert delivery.address == "1 Main Street"
    assert delivery.delivered_at == datetime.datetime(
        2026, 3, 5, 10, 30, tzinfo=datetime.timezone.utc
    )


def test_collapsed_inline_admin_kit(admin_ui, admin_user, order):
    admin_ui.login(admin_user)
    page = admin_ui.edit(order)

    # No need to open the inline first.
    form = page.inlines["deliveries"].add()
    form.populate(address="1 Main Street", delivered_at=datetime.datetime(2026, 3, 5, 10, 30))
    assert form.fields["delivered_at"].value == datetime.datetime(2026, 3, 5, 10, 30)
    result = page.save()

    assert result.success
    assert result.redirected_to_list(Order)
    delivery = Delivery.objects.get(order=order)
    assert delivery.address == "1 Main Street"
    assert delivery.delivered_at == datetime.datetime(
        2026, 3, 5, 10, 30, tzinfo=datetime.timezone.utc
    )
