from django.contrib import admin

from .models import ContactMessage, NewsletterSignup, Order, OrderItem, Product, Variant


class VariantInline(admin.TabularInline):
    model = Variant
    extra = 0
    fields = ("colour", "size", "sku", "stock", "image")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "collection", "price", "active", "is_new", "stock_total")
    list_editable = ("active", "is_new")
    inlines = [VariantInline]
    prepopulated_fields = {"slug": ("name",)}

    @admin.display(description="Price")
    def price(self, o):
        return f"${o.price_cents / 100:.2f}"

    @admin.display(description="Units in stock")
    def stock_total(self, o):
        return sum(v.stock for v in o.variants.all())


@admin.register(Variant)
class VariantAdmin(admin.ModelAdmin):
    list_display = ("sku", "product", "colour", "size", "stock")
    list_editable = ("stock",)
    list_filter = ("product", "colour", "size")
    search_fields = ("sku",)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("variant", "name", "colour", "size", "unit_cents", "qty")
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("number", "status", "email", "total", "created_at", "paid_at")
    list_filter = ("status", "ship_method", "created_at")
    search_fields = ("number", "email", "last_name")
    readonly_fields = ("number", "stripe_session_id", "subtotal_cents", "discount_cents", "shipping_cents", "tax_cents",
                       "total_cents", "created_at", "paid_at", "stock_applied")
    inlines = [OrderItemInline]
    actions = ["mark_shipped"]

    @admin.display(description="Total")
    def total(self, o):
        return f"${o.total_cents / 100:.2f}"

    @admin.action(description="Mark selected paid orders as shipped")
    def mark_shipped(self, request, qs):
        n = qs.filter(status="paid").update(status="fulfilled")
        self.message_user(request, f"{n} order(s) marked shipped.")


@admin.register(NewsletterSignup)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ("email", "source", "created_at")
    search_fields = ("email",)


@admin.register(ContactMessage)
class ContactAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "topic", "order_number", "created_at", "handled")
    list_editable = ("handled",)
    list_filter = ("handled", "topic")
