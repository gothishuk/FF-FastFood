from decimal import Decimal
from types import SimpleNamespace

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import RegisterForm
from .models import Cart, CartItem, Category, Order, OrderItem, Product


def _available_products():
    return Product.objects.filter(is_available=True)


def _recommended(product=None, exclude_ids=None):
    products = list(_available_products())
    if exclude_ids:
        products = [p for p in products if p.pk not in exclude_ids]
    if product is not None:
        products = [p for p in products if p.pk != product.pk]
        same = [p for p in products if p.category_id == product.category_id]
        other = [p for p in products if p.category_id != product.category_id]
        return (same + other)[:4]
    popular = [p for p in products if p.is_popular]
    result, seen = [], set()
    for item in popular + products:
        if item.pk in seen:
            continue
        result.append(item)
        seen.add(item.pk)
        if len(result) == 4:
            break
    return result


def _cart_recommended(exclude_ids=None):
    preferred = ["Ролл", "Баскет 20 крыльев", "Лимонад на розлив", "Рожок"]
    products = list(_available_products())
    exclude = set(exclude_ids or [])
    result = []
    for name in preferred:
        item = next((p for p in products if p.name == name), None)
        if item is not None and item.pk not in exclude:
            result.append(item)
            exclude.add(item.pk)
    if len(result) < 4:
        result += _recommended(exclude_ids=exclude)[:4 - len(result)]
    return result


def home(request):
    categories = Category.objects.prefetch_related(
        Prefetch("products", queryset=_available_products())
    ).all()
    new_products = list(_available_products().filter(is_new=True)[:4])
    if len(new_products) < 4:
        used = [p.pk for p in new_products]
        new_products += list(_available_products().exclude(pk__in=used)[:4 - len(new_products)])
    order = ["Рыбные наггетсы", "Лимонад на розлив", "Стрипсы", "Латте"]
    new_products.sort(key=lambda p: order.index(p.name) if p.name in order else 99)
    products_count = _available_products().count()
    return render(request, "myapp/home.html", {
        "categories": categories,
        "new_products": new_products,
        "products_count": products_count,
    })


def menu(request):
    categories = Category.objects.prefetch_related(
        Prefetch("products", queryset=_available_products())
    ).all()
    return render(request, "myapp/menu.html", {
        "categories": categories,
        "products_count": _available_products().count(),
    })


def product_detail(request, product_id):
    product = get_object_or_404(_available_products(), pk=product_id)
    return render(request, "myapp/product_detail.html", {
        "product": product,
        "similar": _recommended(product),
    })



def _guest_items(request):
    raw = request.session.get("guest_cart", {})
    try:
        ids = [int(key) for key in raw]
    except (TypeError, ValueError):
        return []
    products = Product.objects.filter(pk__in=ids, is_available=True)
    by_id = {p.pk: p for p in products}
    items = []
    for key, qty in raw.items():
        try:
            product = by_id.get(int(key))
            quantity = max(1, min(int(qty), 99))
        except (TypeError, ValueError):
            continue
        if product:
            items.append(SimpleNamespace(
                id=product.pk, product=product, quantity=quantity,
                subtotal=product.price * quantity,
            ))
    return items


def _cart_totals(request, cart):
    subtotal = cart.total
    code = request.session.get("promo_code", "")
    percent = settings.PROMO_CODES.get(code, 0)
    discount = (subtotal * Decimal(percent) / Decimal(100)).quantize(Decimal("0.01"))
    return {
        "subtotal": subtotal,
        "discount": discount,
        "payable": subtotal - discount,
        "promo_code": code,
        "promo_percent": percent,
    }


def cart_detail(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
        items = cart.items.select_related("product", "product__category")
        exclude_ids = set(items.values_list("product_id", flat=True))
    else:
        items = _guest_items(request)
        cart = SimpleNamespace(
            items_count=sum(item.quantity for item in items),
            total=sum((item.subtotal for item in items), Decimal("0.00")),
        )
        exclude_ids = {item.id for item in items}
    return render(request, "myapp/cart.html", {
        "cart": cart,
        "items": items,
        "recommended": _cart_recommended(exclude_ids),
        **_cart_totals(request, cart),
    })


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(_available_products(), pk=product_id)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1
    quantity = max(1, min(quantity, 99))

    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
        item, created = CartItem.objects.get_or_create(cart=cart, product=product)
        if created:
            item.quantity = quantity
        else:
            item.quantity = min(item.quantity + quantity, 99)
        item.save(update_fields=["quantity"])
    else:
        raw = dict(request.session.get("guest_cart", {}))
        key = str(product.pk)
        raw[key] = min(int(raw.get(key, 0)) + quantity, 99)
        request.session["guest_cart"] = raw

    messages.success(request, f"«{product.name}» добавлен в корзину.")
    next_url = request.POST.get("next", "")
    if next_url and url_has_allowed_host_and_scheme(
            next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect("cart")


@require_POST
def cart_update(request, item_id):
    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1

    if request.user.is_authenticated:
        cart = get_object_or_404(Cart, user=request.user)
        item = get_object_or_404(CartItem, pk=item_id, cart=cart)
        if quantity <= 0:
            item.delete()
        else:
            item.quantity = min(quantity, 99)
            item.save(update_fields=["quantity"])
    else:
        raw = dict(request.session.get("guest_cart", {}))
        key = str(item_id)
        if quantity <= 0:
            raw.pop(key, None)
        else:
            raw[key] = min(quantity, 99)
        request.session["guest_cart"] = raw
    return redirect("cart")


@require_POST
def cart_remove(request, item_id):
    if request.user.is_authenticated:
        CartItem.objects.filter(pk=item_id, cart__user=request.user).delete()
    else:
        raw = dict(request.session.get("guest_cart", {}))
        raw.pop(str(item_id), None)
        request.session["guest_cart"] = raw
    messages.info(request, "Позиция удалена из корзины.")
    return redirect("cart")


@require_POST
def apply_promo(request):
    code = request.POST.get("promo", "").strip().upper()
    if code in settings.PROMO_CODES:
        request.session["promo_code"] = code
        messages.success(request, f"Промокод {code} применён.")
    else:
        request.session.pop("promo_code", None)
        messages.error(request, "Такого промокода нет.")
    return redirect("cart")


@login_required
def checkout(request):
    cart = Cart.objects.filter(user=request.user).first()
    if not cart:
        messages.info(request, "Корзина пока пуста.")
        return redirect("cart")
    items = list(cart.items.select_related("product").filter(product__is_available=True))
    if not items:
        messages.info(request, "Корзина пока пуста.")
        return redirect("cart")

    totals = _cart_totals(request, cart)
    if request.method == "POST":
        name = request.POST.get("customer_name", "").strip()
        phone = request.POST.get("phone", "").strip()
        address = request.POST.get("address", "").strip()
        comment = request.POST.get("comment", "").strip()
        if not name or not phone or not address:
            messages.error(request, "Заполните имя, телефон и адрес доставки.")
        else:
            with transaction.atomic():
                order = Order.objects.create(
                    user=request.user,
                    customer_name=name,
                    phone=phone,
                    address=address,
                    comment=comment,
                    total=totals["payable"],
                )
                OrderItem.objects.bulk_create([
                    OrderItem(
                        order=order,
                        product=item.product,
                        product_name=item.product.name,
                        price=item.product.price,
                        quantity=item.quantity,
                    )
                    for item in items
                ])
                cart.items.all().delete()
            request.session.pop("promo_code", None)
            messages.success(request, f"Заказ №{order.pk} оформлен!")
            return redirect("checkout_success", order_id=order.pk)

    return render(request, "myapp/checkout.html", {
        "cart": cart,
        "items": items,
        **totals,
    })


@login_required
def checkout_success(request, order_id):
    order = get_object_or_404(
        Order.objects.prefetch_related("items"), pk=order_id, user=request.user)
    return render(request, "myapp/success.html", {"order": order})


@login_required
def orders(request):
    return render(request, "myapp/orders.html", {
        "orders": request.user.orders.prefetch_related("items").all(),
    })


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(
        Order.objects.prefetch_related("items"), pk=order_id, user=request.user)
    return render(request, "myapp/order_detail.html", {"order": order})


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Аккаунт создан. Добро пожаловать!")
        return redirect("home")
    return render(request, "myapp/register.html", {"form": form})


def promos(request):
    return render(request, "myapp/promos.html")


def about(request):
    return render(request, "myapp/about.html")


def restaurants(request):
    return render(request, "myapp/restaurants.html")


def page_not_found(request, exception=None):
    return render(request, "myapp/404.html", status=404)
