import datetime


class SplitDateTimeWidget:
    """Teaches pytest-django-admin-kit the admin's date-time control: a date input and a
    time input, named after the field with `_0` and `_1`, that hold one value."""

    def marker(self, field):
        return "p.datetime"

    def read(self, field):
        date = self._part(field, 0).input_value()
        time = self._part(field, 1).input_value()
        if not date or not time:
            return None
        return datetime.datetime.fromisoformat(f"{date} {time}")

    def fill(self, field, value):
        self._part(field, 0).fill(value.strftime("%Y-%m-%d"))
        self._part(field, 1).fill(value.strftime("%H:%M:%S"))

    def _part(self, field, index):
        return field.native.locator(f'[name="{field.html_name}_{index}"]')
