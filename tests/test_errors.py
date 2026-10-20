from demo.shop.models import Product


def test_field_errors_admin_kit(admin_ui, admin_user):
    admin_ui.login(admin_user)
    page = admin_ui.create(Product)
    page.populate(
        name="",
        sku="",
        price="19.99",
        released_on="2026-10-20",
        is_active=False,
    )

    result = page.save()

    assert not result.success
    assert page.fields["name"].errors == ["This field is required."]
    assert page.fields["sku"].errors == ["This field is required."]
    assert page.errors.fields == {
        "name": ["This field is required."],
        "sku": ["This field is required."],
    }
    assert page.errors.non_field == []


def test_non_field_errors_admin_kit(admin_ui, admin_user):
    admin_ui.login(admin_user)
    page = admin_ui.create(Product)
    page.populate(
        name="Widget",
        sku="WIDGET-1",
        price="19.99",
        released_on="2026-10-20",
        is_active=True,
    )

    result = page.save()

    assert not result.success
    assert page.errors.non_field == ["An active product must have a category."]
    assert page.errors.fields == {}
