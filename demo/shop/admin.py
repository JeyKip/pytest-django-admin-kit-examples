from django.contrib import admin, messages

from demo.shop.models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "sku", "price", "is_active", "released_on", "category"]
    list_filter = ["is_active"]
    search_fields = ["name", "sku"]
    actions = ["deactivate"]

    @admin.action(description="Deactivate selected products")
    def deactivate(self, request, queryset):
        count = queryset.update(is_active=False)
        self.message_user(request, f"Deactivated {count} products.", messages.SUCCESS)
