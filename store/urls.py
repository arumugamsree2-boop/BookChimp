from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

app_name = "store"

urlpatterns = [
    path("", views.home, name="home"),
    path("books/", views.book_list, name="book_list"),
    path("category/<slug:category_slug>/", views.book_list, name="book_list_by_category"),
    path("book/<slug:slug>/", views.book_detail, name="book_detail"),
    path("book/<slug:slug>/ai-summary/", views.fetch_ai_summary, name="fetch_ai_summary"),
    path("book/<slug:slug>/review/", views.submit_review, name="submit_review"),
    path("book/<slug:slug>/review/delete/", views.delete_review, name="delete_review"),

    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/add/<int:book_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/remove/<int:book_id>/", views.remove_from_cart, name="remove_from_cart"),
    path("cart/update/<int:book_id>/", views.update_cart, name="update_cart"),
    path("cart/coupon/apply/", views.apply_coupon, name="apply_coupon"),
    path("cart/coupon/remove/", views.remove_coupon, name="remove_coupon"),
    path("checkout/", views.checkout, name="checkout"),

    path("wishlist/", views.wishlist_detail, name="wishlist_detail"),
    path("wishlist/toggle/<int:book_id>/", views.toggle_wishlist, name="toggle_wishlist"),

    path("orders/", views.order_history, name="order_history"),

    path("newsletter/subscribe/", views.subscribe_newsletter, name="subscribe_newsletter"),

    # Auth
    path("accounts/signup/", views.signup, name="signup"),
    path("accounts/login/", views.BookChimpLoginView.as_view(), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(next_page="store:home"), name="logout"),
]
