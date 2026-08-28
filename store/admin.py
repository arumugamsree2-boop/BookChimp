from django.contrib import admin
from .models import Category, Book, Subscriber, Order, OrderItem, Review, Wishlist, Coupon


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "category", "price", "stock",
                     "is_bestseller", "is_new_arrival", "is_audiobook", "created_at")
    list_filter = ("category", "is_bestseller", "is_new_arrival", "is_audiobook")
    search_fields = ("title", "author")
    prepopulated_fields = {"slug": ("title",)}
    list_editable = ("price", "stock", "is_bestseller", "is_new_arrival", "is_audiobook")
    fieldsets = (
        ("Basic Info", {
            "fields": ("title", "slug", "author", "category", "price", "stock")
        }),
        ("Content", {
            "fields": ("description", "cover_image", "cover_image_url", "ai_summary")
        }),
        ("Featured Sections", {
            "fields": ("is_bestseller", "is_new_arrival", "is_audiobook")
        }),
    )


@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ("email", "subscribed_at")
    search_fields = ("email",)
    readonly_fields = ("subscribed_at",)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("book", "price", "quantity")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "full_name", "email", "subtotal_amount",
                     "discount_amount", "coupon_code", "total_amount", "is_paid", "created_at")
    list_filter = ("is_paid", "created_at")
    search_fields = ("full_name", "email", "coupon_code")
    inlines = [OrderItemInline]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("book", "user", "rating", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("book__title", "user__username", "comment")


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ("user", "book", "added_at")
    search_fields = ("user__username", "book__title")


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ("code", "discount_percent", "active", "usage_limit", "times_used", "valid_from", "valid_to")
    list_filter = ("active",)
    search_fields = ("code",)


admin.site.site_header = "Online Book Store Admin"
admin.site.site_title = "Book Store Admin"
admin.site.index_title = "Manage Books, Categories & Subscribers"
