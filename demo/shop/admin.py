from django.contrib import admin, messages

from demo.shop.models import Bundle, Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "sku", "price", "is_active", "released_on", "category"]
    list_filter = ["is_active"]
    search_fields = ["name", "sku"]
    actions = ["deactivate"]
    # The autocomplete box pages through the products, so they need a fixed order.
    ordering = ["-pk"]

    @admin.action(description="Deactivate selected products")
    def deactivate(self, request, queryset):
        count = queryset.update(is_active=False)
        self.message_user(request, f"Deactivated {count} products.", messages.SUCCESS)


@admin.register(Bundle)
class BundleAdmin(admin.ModelAdmin):
    filter_horizontal = ["products"]
    autocomplete_fields = ["main_product"]
    raw_id_fields = ["category", "other_categories"]
