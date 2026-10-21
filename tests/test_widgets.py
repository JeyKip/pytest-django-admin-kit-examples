import datetime

from demo.shop.models import Category


def test_custom_widget_read_admin_kit(admin_ui, admin_user, db):
    category = Category.objects.create(
        name="Tools",
        published_at=datetime.datetime(2026, 10, 20, 10, 30, tzinfo=datetime.timezone.utc),
    )
    admin_ui.login(admin_user)

    page = admin_ui.edit(category)

    assert page.fields["published_at"].value == datetime.datetime(2026, 10, 20, 10, 30)


def test_custom_widget_fill_admin_kit(admin_ui, admin_user):
    admin_ui.login(admin_user)
    page = admin_ui.create(Category)

    page.populate(name="Tools", published_at=datetime.datetime(2026, 10, 20, 10, 30))

    assert page.fields["published_at"].value == datetime.datetime(2026, 10, 20, 10, 30)

    result = page.save()

    assert result.success
    assert Category.objects.get(name="Tools").published_at == datetime.datetime(
        2026, 10, 20, 10, 30, tzinfo=datetime.timezone.utc
    )
