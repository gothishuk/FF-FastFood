from .models import Cart, CartItem, Product


class MergeGuestCartMiddleware:
    """Переносит корзину гостя в корзину пользователя после входа."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            raw = request.session.get("guest_cart")
            if raw:
                cart, _ = Cart.objects.get_or_create(user=request.user)
                for key, qty in raw.items():
                    product = Product.objects.filter(
                        pk=key, is_available=True).first()
                    if not product:
                        continue
                    try:
                        quantity = max(1, min(int(qty), 99))
                    except (TypeError, ValueError):
                        continue
                    item, created = CartItem.objects.get_or_create(
                        cart=cart, product=product)
                    if created:
                        item.quantity = quantity
                    else:
                        item.quantity = min(item.quantity + quantity, 99)
                    item.save(update_fields=["quantity"])
                request.session.pop("guest_cart", None)
        return self.get_response(request)
