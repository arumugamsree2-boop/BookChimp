from .cart import Cart
from .models import Category, Wishlist


def cart_context(request):
    cart = Cart(request)
    return {"cart_item_count": len(cart)}


def categories_context(request):
    return {"nav_categories": Category.objects.all()}


def wishlist_context(request):
    if request.user.is_authenticated:
        count = Wishlist.objects.filter(user=request.user).count()
    else:
        count = 0
    return {"wishlist_item_count": count}
