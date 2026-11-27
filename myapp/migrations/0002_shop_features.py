# Generated for the FF Fast Food project.
import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("myapp", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="category",
            options={"ordering": ("sort_order", "name"), "verbose_name": "Категория", "verbose_name_plural": "Категории"},
        ),
        migrations.AlterModelOptions(
            name="product",
            options={"ordering": ("-is_new", "name"), "verbose_name": "Товар", "verbose_name_plural": "Товары"},
        ),
        migrations.AddField(model_name="category", name="slug", field=models.SlugField(blank=True, max_length=120)),
        migrations.AddField(model_name="category", name="sort_order", field=models.PositiveSmallIntegerField(default=0)),
        migrations.AlterField(model_name="product", name="description", field=models.TextField(blank=True)),
        migrations.AddField(model_name="product", name="image", field=models.CharField(blank=True, help_text="Путь к изображению в static или URL", max_length=255)),
        migrations.AddField(model_name="product", name="emoji", field=models.CharField(blank=True, default="🍔", max_length=12)),
        migrations.AddField(model_name="product", name="is_new", field=models.BooleanField(default=False)),
        migrations.AddField(model_name="product", name="is_popular", field=models.BooleanField(default=False)),
        migrations.AddField(model_name="product", name="created_at", field=models.DateTimeField(default=django.utils.timezone.now)),
        migrations.CreateModel(name="Cart", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("updated_at", models.DateTimeField(auto_now=True)),
            ("user", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="cart", to=settings.AUTH_USER_MODEL)),
        ], options={"verbose_name": "Корзина", "verbose_name_plural": "Корзины"}),
        migrations.CreateModel(name="CartItem", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("quantity", models.PositiveSmallIntegerField(default=1)),
            ("cart", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="items", to="myapp.cart")),
            ("product", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="cart_items", to="myapp.product")),
        ], options={"verbose_name": "Позиция корзины", "verbose_name_plural": "Позиции корзины"}),
        migrations.AddConstraint(model_name="cartitem", constraint=models.UniqueConstraint(fields=("cart", "product"), name="unique_product_in_cart")),
        migrations.CreateModel(name="Order", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("customer_name", models.CharField(max_length=120, verbose_name="Имя получателя")),
            ("phone", models.CharField(max_length=30, verbose_name="Телефон")),
            ("address", models.CharField(max_length=255, verbose_name="Адрес доставки")),
            ("comment", models.TextField(blank=True, verbose_name="Комментарий")),
            ("status", models.CharField(choices=[("new", "Новый"), ("confirmed", "Подтверждён"), ("cooking", "Готовится"), ("delivery", "Передан в доставку"), ("done", "Выполнен"), ("cancelled", "Отменён")], default="new", max_length=20, verbose_name="Статус")),
            ("total", models.DecimalField(decimal_places=2, default=0, max_digits=10, verbose_name="Сумма заказа")),
            ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")),
            ("user", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="orders", to=settings.AUTH_USER_MODEL)),
        ], options={"ordering": ("-created_at",), "verbose_name": "Заказ", "verbose_name_plural": "Заказы"}),
        migrations.CreateModel(name="OrderItem", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("product_name", models.CharField(max_length=100, verbose_name="Название товара")),
            ("price", models.DecimalField(decimal_places=2, max_digits=8, verbose_name="Цена на момент заказа")),
            ("quantity", models.PositiveSmallIntegerField(verbose_name="Количество")),
            ("order", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="items", to="myapp.order")),
            ("product", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="order_items", to="myapp.product")),
        ], options={"verbose_name": "Позиция заказа", "verbose_name_plural": "Позиции заказа"}),
    ]
