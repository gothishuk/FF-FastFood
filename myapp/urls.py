from django.contrib.auth import views as auth_views
from django.urls import path, re_path

from . import views
from .forms import LoginForm

urlpatterns = [
    path("", views.home, name="home"),
    path("menu/", views.menu, name="menu"),
    path("product/<int:product_id>/", views.product_detail, name="product_detail"),
    path("cart/", views.cart_detail, name="cart"),
    path("cart/add/<int:product_id>/", views.cart_add, name="cart_add"),
    path("cart/update/<int:item_id>/", views.cart_update, name="cart_update"),
    path("cart/remove/<int:item_id>/", views.cart_remove, name="cart_remove"),
    path("cart/promo/", views.apply_promo, name="apply_promo"),
    path("checkout/", views.checkout, name="checkout"),
    path("checkout/success/<int:order_id>/", views.checkout_success,
         name="checkout_success"),
    path("orders/", views.orders, name="orders"),
    path("orders/<int:order_id>/", views.order_detail, name="order_detail"),
    path("login/", auth_views.LoginView.as_view(
        template_name="myapp/login.html",
        authentication_form=LoginForm,
        redirect_authenticated_user=True,
    ), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("register/", views.register, name="register"),
    path("promos/", views.promos, name="promos"),
    path("about/", views.about, name="about"),
    path("restaurants/", views.restaurants, name="restaurants"),
    path("404/", views.page_not_found, name="not_found"),
    re_path(r"^.*$", views.page_not_found),
]
