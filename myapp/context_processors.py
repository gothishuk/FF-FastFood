from .models import Cart


def cart_count(request):
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
        return {"cart_count": cart.items_count if cart else 0}

    total = 0
    for qty in request.session.get("guest_cart", {}).values():
        try:
            total += int(qty)
        except (TypeError, ValueError):
            continue
    return {"cart_count": total}
