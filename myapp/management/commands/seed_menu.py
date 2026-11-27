from django.core.management.base import BaseCommand

from myapp.models import CartItem, Category, OrderItem, Product

MENU = {
    "Курица": [
        ("Чизбургер", "Сочная куриная котлета, сыр, свежие овощи и фирменный соус.",
         "100", "cheeseburger.png", False, True),
        ("Ролл", "Тонкая лепёшка, курица, овощи и сливочный соус.",
         "200", "roll.png", False, False),
        ("Баскет 20 крыльев", "Хрустящие куриные крылышки с золотистой корочкой.",
         "800", "basket.png", False, False),
        ("Стрипсы", "Нежное куриное филе в хрустящей панировке.",
         "120", "strips.png", True, True),
    ],
    "Рыба": [
        ("Фишбургер", "Рыбная котлета, салат и нежный соус в мягкой булочке.",
         "200", "fishburger.png", False, False),
        ("Ролл с рыбой", "Рыба, свежие овощи и фирменный соус.",
         "250", "fishroll.png", False, False),
        ("Рыбные наггетсы", "Аппетитные кусочки рыбы в хрустящей панировке.",
         "170", "fishnuggets.png", True, False),
    ],
    "Десерты": [
        ("Пирожок с вишней", "Сладкая вишнёвая начинка в хрустящем тесте.",
         "80", "pie.png", False, False),
        ("Чизкейк карамельный", "Нежный сливочный десерт с карамелью.",
         "130", "cheesecake.png", False, False),
        ("Рожок", "Мягкое сливочное мороженое.",
         "55", "cone.png", False, False),
        ("Маффин", "Воздушный шоколадный маффин.",
         "70", "muffin.png", False, False),
    ],
    "Напитки": [
        ("Латте", "Кофейный напиток с молочной пенкой.",
         "150", "latte.png", True, False),
        ("Лимонад на розлив", "Освежающий лимонад собственного приготовления.",
         "200", "lemonade.png", True, False),
        ("Чай чёрный", "Ароматный чёрный чай.",
         "50", "tea.png", False, False),
        ("Сок яблочный", "Освежающий яблочный сок.",
         "55", "juice.png", False, False),
    ],
}

EMOJI = {
    "Чизбургер": "🍔", "Ролл": "🌯", "Баскет 20 крыльев": "🍗",
    "Стрипсы": "🍗", "Фишбургер": "🍔", "Ролл с рыбой": "🌯",
    "Рыбные наггетсы": "🐟", "Пирожок с вишней": "🥧",
    "Чизкейк карамельный": "🍰", "Рожок": "🍦", "Маффин": "🧁",
    "Латте": "☕", "Лимонад на розлив": "🍋", "Чай чёрный": "🍵",
    "Сок яблочный": "🧃",
}


class Command(BaseCommand):
    help = "Пересоздаёт демонстрационное меню FF в стиле макета"

    def handle(self, *args, **options):
        if not OrderItem.objects.exists():
            # Демо-база: убираем старые категории и дубли товаров.
            CartItem.objects.all().delete()
            Product.objects.all().delete()
            Category.objects.all().delete()
        else:
            self.stdout.write(self.style.WARNING(
                "В базе есть заказы — старые товары не удаляю, обновляю по именам."
            ))

        category_names = set(MENU)
        for order, (category_name, products) in enumerate(MENU.items()):
            category, _ = Category.objects.update_or_create(
                name=category_name,
                defaults={"sort_order": order * 10, "description": ""},
            )
            for name, description, price, image, is_new, is_popular in products:
                Product.objects.update_or_create(
                    name=name,
                    category=category,
                    defaults={
                        "description": description,
                        "price": price,
                        "image": f"myapp/images/products/{image}",
                        "emoji": EMOJI.get(name, "🍔"),
                        "is_available": True,
                        "is_new": is_new,
                        "is_popular": is_popular,
                    },
                )

        Category.objects.exclude(name__in=category_names).filter(
            products__isnull=True).delete()
        self.stdout.write(self.style.SUCCESS(
            f"Меню FF готово: {Category.objects.count()} категории, "
            f"{Product.objects.count()} позиций."
        ))
