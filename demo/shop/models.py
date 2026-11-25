from django.core.exceptions import ValidationError
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100)
    # The admin draws a date-time as two inputs, one for the date and one for the time.
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=100)
    sku = models.CharField(max_length=20, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)
    released_on = models.DateField()
    category = models.ForeignKey(Category, on_delete=models.PROTECT, null=True, blank=True)

    def __str__(self):
        return self.name

    # A rule about two fields together, so the admin form shows an error that belongs to
    # no single field.
    def clean(self):
        if self.is_active and self.category_id is None:
            raise ValidationError("An active product must have a category.")


# Its fields are the ones the admin has special controls for; see `BundleAdmin`.
class Bundle(models.Model):
    name = models.CharField(max_length=100)
    manual = models.FileField(upload_to="manuals", blank=True)
    products = models.ManyToManyField(Product, blank=True)
    main_product = models.ForeignKey(
        Product, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, null=True, blank=True, related_name="+"
    )
    other_categories = models.ManyToManyField(Category, blank=True, related_name="+")

    def __str__(self):
        return self.name
