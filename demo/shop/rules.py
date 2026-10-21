from decimal import Decimal


def as_decimal(rendered):
    return Decimal(rendered.text)
