import json
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST

from .ai_summary import generate_book_summary
from .cart import Cart
from .forms import SubscriberForm, CheckoutForm, SignUpForm, ReviewForm, CouponForm
from .models import Book, Category, Order, OrderItem, Review, Wishlist, Coupon

RECENTLY_VIEWED_SESSION_KEY = "recently_viewed"
RECENTLY_VIEWED_MAX = 8


def home(request):
    categories = Category.objects.all()
    bestsellers = Book.objects.filter(is_bestseller=True)[:8]
    new_arrivals = Book.objects.filter(is_new_arrival=True)[:8]
    audiobooks = Book.objects.filter(is_audiobook=True)[:8]
    subscriber_form = SubscriberForm()
    return render(request, "store/home.html", {
        "categories": categories,
        "bestsellers": bestsellers,
        "new_arrivals": new_arrivals,
        "audiobooks": audiobooks,
        "subscriber_form": subscriber_form,
    })


def book_list(request, category_slug=None):
    categories = Category.objects.all()
    books = Book.objects.all()
    category = None
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        books = books.filter(category=category)

    query = request.GET.get("q")
    if query:
        books = books.filter(Q(title__icontains=query) | Q(author__icontains=query))

    author = request.GET.get("author")
    if author:
        books = books.filter(author__icontains=author)

    min_price = request.GET.get("min_price")
    max_price = request.GET.get("max_price")
    if min_price:
        books = books.filter(price__gte=min_price)
    if max_price:
        books = books.filter(price__lte=max_price)

    sort = request.GET.get("sort", "")
    sort_map = {
        "price_low": "price",
        "price_high": "-price",
        "newest": "-created_at",
        "rating": None,  # handled after annotate
    }
    from django.db.models import Avg as _Avg
    books = books.annotate(avg_rating=_Avg("reviews__rating"))
    if sort == "rating":
        books = books.order_by("-avg_rating")
    elif sort in sort_map and sort_map[sort]:
        books = books.order_by(sort_map[sort])

    paginator = Paginator(books, 12)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    querydict = request.GET.copy()
    querydict.pop("page", None)

    return render(request, "store/book_list.html", {
        "categories": categories,
        "category": category,
        "books": page_obj,
        "page_obj": page_obj,
        "query": query or "",
        "author": author or "",
        "min_price": min_price or "",
        "max_price": max_price or "",
        "sort": sort,
        "base_qs": querydict.urlencode(),
    })


def _track_recently_viewed(request, book_id):
    viewed = request.session.get(RECENTLY_VIEWED_SESSION_KEY, [])
    viewed = [b for b in viewed if b != book_id]
    viewed.insert(0, book_id)
    request.session[RECENTLY_VIEWED_SESSION_KEY] = viewed[:RECENTLY_VIEWED_MAX]
    request.session.modified = True


def book_detail(request, slug):
    book = get_object_or_404(Book, slug=slug)
    related_books = Book.objects.filter(category=book.category).exclude(pk=book.pk)[:4]

    reviews = book.reviews.select_related("user")
    user_review = None
    review_form = None
    if request.user.is_authenticated:
        user_review = reviews.filter(user=request.user).first()
        review_form = ReviewForm(instance=user_review)

    is_wishlisted = False
    if request.user.is_authenticated:
        is_wishlisted = Wishlist.objects.filter(user=request.user, book=book).exists()

    _track_recently_viewed(request, book.id)
    recently_viewed_ids = [b for b in request.session.get(RECENTLY_VIEWED_SESSION_KEY, []) if b != book.id]
    recently_viewed = Book.objects.filter(id__in=recently_viewed_ids)
    recently_viewed = sorted(recently_viewed, key=lambda b: recently_viewed_ids.index(b.id))[:4]

    return render(request, "store/book_detail.html", {
        "book": book,
        "related_books": related_books,
        "reviews": reviews,
        "user_review": user_review,
        "review_form": review_form,
        "is_wishlisted": is_wishlisted,
        "recently_viewed": recently_viewed,
    })


@login_required
@require_POST
def submit_review(request, slug):
    book = get_object_or_404(Book, slug=slug)
    existing = Review.objects.filter(book=book, user=request.user).first()
    form = ReviewForm(request.POST, instance=existing)
    if form.is_valid():
        review = form.save(commit=False)
        review.book = book
        review.user = request.user
        review.save()
        messages.success(request, "Thanks for your review!")
    else:
        messages.error(request, "Please provide a valid rating.")
    return redirect(book.get_absolute_url())


@login_required
@require_POST
def delete_review(request, slug):
    book = get_object_or_404(Book, slug=slug)
    Review.objects.filter(book=book, user=request.user).delete()
    messages.info(request, "Your review was removed.")
    return redirect(book.get_absolute_url())


@login_required
@require_POST
def toggle_wishlist(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    item, created = Wishlist.objects.get_or_create(user=request.user, book=book)
    if not created:
        item.delete()
        messages.info(request, f"'{book.title}' removed from your wishlist.")
    else:
        messages.success(request, f"'{book.title}' added to your wishlist.")
    return redirect(request.POST.get("next") or book.get_absolute_url())


@login_required
def wishlist_detail(request):
    items = Wishlist.objects.filter(user=request.user).select_related("book")
    return render(request, "store/wishlist.html", {"items": items})


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items__book")
    return render(request, "store/order_history.html", {"orders": orders})


def signup(request):
    if request.user.is_authenticated:
        return redirect("store:home")
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            messages.success(request, f"Welcome to BookChimp, {user.username}!")
            return redirect("store:home")
    else:
        form = SignUpForm()
    return render(request, "store/signup.html", {"form": form})


class BookChimpLoginView(LoginView):
    template_name = "store/login.html"
    redirect_authenticated_user = True


@require_POST
def fetch_ai_summary(request, slug):
    """AJAX endpoint used by the book detail page to fetch/cache an AI summary."""
    book = get_object_or_404(Book, slug=slug)
    if book.ai_summary:
        return JsonResponse({"summary": book.ai_summary, "cached": True})

    summary = generate_book_summary(book.title, book.author)
    book.ai_summary = summary
    book.save(update_fields=["ai_summary"])
    return JsonResponse({"summary": summary, "cached": False})


@require_POST
def add_to_cart(request, book_id):
    cart = Cart(request)
    book = get_object_or_404(Book, id=book_id)
    quantity = int(request.POST.get("quantity", 1))

    current_qty = 0
    for item in cart:
        if item["book"].id == book.id:
            current_qty = item["quantity"]
            break

    if book.stock <= 0:
        messages.error(request, f"Sorry, '{book.title}' is out of stock.")
    elif current_qty + quantity > book.stock:
        messages.error(request, f"Only {book.stock} unit(s) of '{book.title}' available.")
    else:
        cart.add(book, quantity=quantity)
        messages.success(request, f"'{book.title}' added to your cart.")
    return redirect(request.POST.get("next") or "store:cart_detail")


@require_POST
def remove_from_cart(request, book_id):
    cart = Cart(request)
    book = get_object_or_404(Book, id=book_id)
    cart.remove(book)
    messages.info(request, f"'{book.title}' removed from your cart.")
    return redirect("store:cart_detail")


@require_POST
def update_cart(request, book_id):
    cart = Cart(request)
    book = get_object_or_404(Book, id=book_id)
    quantity = int(request.POST.get("quantity", 1))
    cart.update(book, quantity)
    return redirect("store:cart_detail")


COUPON_SESSION_KEY = "coupon_code"


def cart_detail(request):
    cart = Cart(request)
    coupon = None
    discount_amount = Decimal("0.00")
    code = request.session.get(COUPON_SESSION_KEY)
    if code:
        coupon = Coupon.objects.filter(code__iexact=code).first()
        if coupon and coupon.is_valid():
            discount_amount = (cart.get_total_price() * coupon.discount_percent) / Decimal("100")
        else:
            coupon = None
            del request.session[COUPON_SESSION_KEY]

    return render(request, "store/cart_detail.html", {
        "cart": cart,
        "coupon_form": CouponForm(),
        "coupon": coupon,
        "discount_amount": discount_amount,
        "grand_total": cart.get_total_price() - discount_amount,
    })


@require_POST
def apply_coupon(request):
    form = CouponForm(request.POST)
    if form.is_valid():
        code = form.cleaned_data["code"].strip()
        coupon = Coupon.objects.filter(code__iexact=code).first()
        if coupon and coupon.is_valid():
            request.session[COUPON_SESSION_KEY] = coupon.code
            messages.success(request, f"Coupon '{coupon.code}' applied — {coupon.discount_percent}% off!")
        else:
            messages.error(request, "That coupon code is invalid or expired.")
    return redirect("store:cart_detail")


@require_POST
def remove_coupon(request):
    request.session.pop(COUPON_SESSION_KEY, None)
    messages.info(request, "Coupon removed.")
    return redirect("store:cart_detail")


def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.warning(request, "Your cart is empty.")
        return redirect("store:book_list")

    # Re-validate stock before allowing checkout
    for item in cart:
        if item["quantity"] > item["book"].stock:
            messages.error(
                request,
                f"Only {item['book'].stock} unit(s) of '{item['book'].title}' are available. "
                f"Please update your cart."
            )
            return redirect("store:cart_detail")

    coupon = None
    discount_amount = Decimal("0.00")
    code = request.session.get(COUPON_SESSION_KEY)
    if code:
        coupon = Coupon.objects.filter(code__iexact=code).first()
        if coupon and coupon.is_valid():
            discount_amount = (cart.get_total_price() * coupon.discount_percent) / Decimal("100")
        else:
            coupon = None

    subtotal = cart.get_total_price()
    grand_total = subtotal - discount_amount

    initial = {}
    if request.user.is_authenticated:
        initial = {"full_name": request.user.get_full_name() or request.user.username, "email": request.user.email}

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = Order.objects.create(
                user=request.user if request.user.is_authenticated else None,
                full_name=form.cleaned_data["full_name"],
                email=form.cleaned_data["email"],
                address=form.cleaned_data["address"],
                subtotal_amount=subtotal,
                discount_amount=discount_amount,
                coupon_code=coupon.code if coupon else "",
                total_amount=grand_total,
                is_paid=True,
            )
            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    book=item["book"],
                    price=item["price"],
                    quantity=item["quantity"],
                )
                # Reduce stock now that the order is placed
                book = item["book"]
                book.stock = max(0, book.stock - item["quantity"])
                book.save(update_fields=["stock"])

            if coupon:
                coupon.times_used += 1
                coupon.save(update_fields=["times_used"])
                request.session.pop(COUPON_SESSION_KEY, None)

            cart.clear()

            try:
                send_mail(
                    subject=f"BookChimp — Order #{order.pk} Confirmation",
                    message=(
                        f"Hi {order.full_name},\n\n"
                        f"Thanks for your order! We've received Order #{order.pk} "
                        f"totalling ₹{order.total_amount}.\n\n"
                        f"We'll get your books ready for delivery soon.\n\n"
                        f"— BookChimp"
                    ),
                    from_email=None,
                    recipient_list=[order.email],
                    fail_silently=True,
                )
            except Exception:
                pass

            return render(request, "store/checkout_success.html", {"order": order})
    else:
        form = CheckoutForm(initial=initial)

    return render(request, "store/checkout.html", {
        "cart": cart,
        "form": form,
        "coupon": coupon,
        "discount_amount": discount_amount,
        "grand_total": grand_total,
    })


@require_POST
def subscribe_newsletter(request):
    form = SubscriberForm(request.POST)
    if form.is_valid():
        form.save()
        messages.success(request, "You have subscribed to our newsletter. Thank you!")
    else:
        if "email" in form.errors:
            messages.error(request, "That email is invalid or already subscribed.")
    return redirect(request.POST.get("next") or "store:home")
