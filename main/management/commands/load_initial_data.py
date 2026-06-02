from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from main.models import (
    Country, City, MealType, Resort, ResortImage,
    HikingRoute, Article, UserProfile
)
from decimal import Decimal
from datetime import date, timedelta
from django.utils import timezone

class Command(BaseCommand):
    help = 'Загружает начальные данные (страны, курорты, маршруты, статьи)'

    def handle(self, *args, **options):
        self.stdout.write("Загрузка начальных данных...")

        # Очистка
        ResortImage.objects.all().delete()
        Resort.objects.all().delete()
        HikingRoute.objects.all().delete()
        Article.objects.all().delete()
        City.objects.all().delete()
        Country.objects.all().delete()
        MealType.objects.all().delete()
        UserProfile.objects.filter(user__is_superuser=False).delete()
        User.objects.filter(is_superuser=False).delete()

        # Типы питания
        meals = [
            {'name': 'Только завтрак', 'code': 'ro'},
            {'name': 'Полупансион', 'code': 'hb'},
            {'name': 'Полный пансион', 'code': 'fb'},
            {'name': 'All Inclusive', 'code': 'ai'},
            {'name': 'Ultra All Inclusive', 'code': 'ai+'},
        ]
        meal_objs = {}
        for m in meals:
            meal_objs[m['code']] = MealType.objects.create(**m)

        # Страны и города
        countries_data = [
            {'name': 'Италия', 'capital': 'Рим', 'official_language': 'Итальянский', 'currency': 'EUR', 'timezone': 'UTC+1', 'description': 'Страна с богатой историей.'},
            {'name': 'Франция', 'capital': 'Париж', 'official_language': 'Французский', 'currency': 'EUR', 'timezone': 'UTC+1', 'description': 'Страна моды и вина.'},
            {'name': 'Япония', 'capital': 'Токио', 'official_language': 'Японский', 'currency': 'JPY', 'timezone': 'UTC+9', 'description': 'Страна восходящего солнца.'},
        ]
        countries = {}
        for data in countries_data:
            country = Country.objects.create(**data)
            countries[country.name] = country
            City.objects.create(country=country, name=data['capital'], description=f"Столица {country.name}")

        # Курорты
        resorts_data = [
            {'name': 'Римское вдохновение', 'country': 'Италия', 'city': 'Рим', 'description': 'Исторический центр', 'includes': 'Трансфер, завтрак', 'price_per_night_rub': 8500, 'min_nights': 5, 'rating': 4.7, 'meal': 'ro'},
            {'name': 'Парижское очарование', 'country': 'Франция', 'city': 'Париж', 'description': 'Вид на Эйфелеву башню', 'includes': 'Завтрак, экскурсия', 'price_per_night_rub': 12500, 'min_nights': 3, 'rating': 4.9, 'meal': 'hb'},
            {'name': 'Токийский релакс', 'country': 'Япония', 'city': 'Токио', 'description': 'Онсен, сакура', 'includes': 'Ужин, спа', 'price_per_night_rub': 11000, 'min_nights': 4, 'rating': 4.8, 'meal': 'ai'},
        ]
        for data in resorts_data:
            resort = Resort.objects.create(
                name=data['name'],
                country=countries[data['country']],
                city=City.objects.get(name=data['city']),
                description=data['description'],
                includes=data['includes'],
                price_per_night_rub=Decimal(data['price_per_night_rub']),
                min_nights=data['min_nights'],
                rating=data['rating'],
                meal_type=meal_objs[data['meal']]
            )
            self.stdout.write(f"  Добавлен курорт: {resort.name}")

        # Пешие маршруты
        routes_data = [
            {'name': 'Тропа Аппенин', 'country': 'Италия', 'duration_hours': 4, 'distance_km': 12, 'difficulty': 'medium', 'start_point': 'Рим', 'end_point': 'Ватикан', 'description': 'Живописный маршрут по историческим местам.'},
            {'name': 'Лувр – Эйфелева башня', 'country': 'Франция', 'duration_hours': 3, 'distance_km': 5, 'difficulty': 'easy', 'start_point': 'Лувр', 'end_point': 'Эйфелева башня', 'description': 'Прогулка по центру Парижа.'},
        ]
        for data in routes_data:
            route = HikingRoute.objects.create(
                name=data['name'],
                country=countries[data['country']],
                duration_hours=data['duration_hours'],
                distance_km=data['distance_km'],
                difficulty=data['difficulty'],
                start_point=data['start_point'],
                end_point=data['end_point'],
                description=data['description']
            )
            self.stdout.write(f"  Добавлен маршрут: {route.name}")

        # Статьи блога
        articles_data = [
            {'title': '10 причин посетить Италию', 'content': 'Италия славится кухней, архитектурой...', 'country': 'Италия'},
            {'title': 'Париж – город любви', 'content': 'Романтика, музеи, бульвары...', 'country': 'Франция'},
        ]
        for data in articles_data:
            article = Article.objects.create(
                title=data['title'],
                content=data['content'],
                country=countries[data['country']],
                published_at=timezone.now()
            )
            self.stdout.write(f"  Добавлена статья: {article.title}")

        self.stdout.write(self.style.SUCCESS("✅ Начальные данные загружены!"))