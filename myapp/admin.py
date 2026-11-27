from django.contrib import admin
from django.utils.html import format_html

from .models import Cart, CartItem, Category, Order, OrderItem, Product

admin.site.site_header = "FF Fast Food — админка"
admin.site.site_title = "FF Fast Food"
admin.site.index_title = "Управление магазином"


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "sort_order")
    list_editable = ("sort_order",)
    prepopulated_fields = {"slug": ("name",)}
    ordering = ("sort_order", "name")
    search_fields = ("name",)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("preview", "name", "category", "price", "is_available",
                    "is_new", "is_popular")
    list_editable = ("price", "is_available", "is_new", "is_popular")
    list_filter = ("category", "is_available", "is_new", "is_popular")
    search_fields = ("name", "description")
    list_select_related = ("category",)
    save_on_top = True

    @admin.display(description="Фото")
    def preview(self, obj):
        if obj.image_url:
            return format_html(
                '<img src="{}" alt="" style="width:40px;height:40px;'
                'object-fit:contain;display:block">', obj.image_url)
        return "—"


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ("product", "quantity")


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("user", "items_count", "total", "updated_at")
    readonly_fields = ("user", "updated_at", "items_count", "total")
    inlines = (CartItemInline,)
    search_fields = ("user__username",)


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ("cart", "product", "quantity", "subtotal")
    list_filter = ("product__category",)
    search_fields = ("cart__user__username", "product__name")
    list_select_related = ("cart__user", "product")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    readonly_fields = ("product", "product_name", "price", "quantity")


@admin.action(description="Подтвердить выбранные заказы")
def mark_confirmed(modeladmin, request, queryset):
    queryset.update(status="confirmed")


@admin.action(description="Передать в доставку")
def mark_delivery(modeladmin, request, queryset):
    queryset.update(status="delivery")


@admin.action(description="Отметить выполненными")
def mark_done(modeladmin, request, queryset):
    queryset.update(status="done")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer_name", "phone", "status", "total",
                    "created_at")
    list_filter = ("status", "created_at")
    list_editable = ("status",)
    search_fields = ("customer_name", "phone", "address", "id")
    date_hierarchy = "created_at"
    readonly_fields = ("user", "total", "created_at")
    inlines = (OrderItemInline,)
    actions = (mark_confirmed, mark_delivery, mark_done)
    fieldsets = (
        ("Заказ", {"fields": ("user", "status", "total", "created_at")}),
        ("Доставка", {"fields": ("customer_name", "phone", "address",
                                 "comment")}),
    )


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("order", "product_name", "price", "quantity", "subtotal")
    search_fields = ("order__id", "product_name")
    list_select_related = ("order",)
