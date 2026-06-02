# main/tests.py
from django.test import TestCase
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from decimal import Decimal
from datetime import date, timedelta
from .models import (
    Country, City, Attraction, MealType, Resort, ResortImage,
    HikingRoute, UserProfile, Booking, PromoCode, Review,
    Article, ChatMessage, Favorite
)

class CountryModelTest(TestCase):
    def setUp(self):
        self.country = Country.objects.create(
            name='Тестовая страна',
            capital='Тестовая столица',
            official_language='Тестовый язык',
            currency='TST',
            timezone='UTC+0',
            description='Описание'
        )

    def test_country_creation(self):
        self.assertEqual(self.country.name, 'Тестовая страна')
        self.assertEqual(self.country.slug, 'testovaya-strana')

    def test_str_method(self):
        self.assertEqual(str(self.country), 'Тестовая страна')

class CityModelTest(TestCase):
    def setUp(self):
        self.country = Country.objects.create(name='Страна', capital='Столица')
        self.city = City.objects.create(
            country=self.country,
            name='Тестовый город',
            description='Описание города'
        )

    def test_city_creation(self):
        self.assertEqual(self.city.name, 'Тестовый город')
        self.assertEqual(self.city.country, self.country)

class ResortModelTest(TestCase):
    def setUp(self):
        self.country = Country.objects.create(name='Страна')
        self.city = City.objects.create(country=self.country, name='Город')
        self.meal = MealType.objects.create(name='All Inclusive', code='ai')
        self.resort = Resort.objects.create(
            name='Тестовый курорт',
            country=self.country,
            city=self.city,
            description='Описание',
            includes='Всё включено',
            price_per_night_rub=Decimal('5000.00'),
            min_nights=3,
            rating=4.5,
            meal_type=self.meal
        )

    def test_resort_creation(self):
        self.assertEqual(self.resort.name, 'Тестовый курорт')
        self.assertEqual(self.resort.price_per_night_rub, Decimal('5000.00'))

class BookingModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='12345')
        self.country = Country.objects.create(name='Страна')
        self.city = City.objects.create(country=self.country, name='Город')
        self.resort = Resort.objects.create(
            name='Курорт',
            country=self.country,
            city=self.city,
            price_per_night_rub=Decimal('3000.00'),
            min_nights=2
        )
        self.booking = Booking.objects.create(
            user=self.user,
            resort=self.resort,
            check_in=date.today(),
            check_out=date.today() + timedelta(days=3),
            guests=2,
            total_price=Decimal('9000.00')
        )

    def test_booking_total_price(self):
        self.assertEqual(self.booking.total_price, Decimal('9000.00'))

    def test_nights_property(self):
        self.assertEqual(self.booking.nights, 3)

class PromoCodeModelTest(TestCase):
    def setUp(self):
        self.promo = PromoCode.objects.create(
            code='TEST10',
            discount_percent=10,
            valid_from=date.today() - timedelta(days=1),
            valid_to=date.today() + timedelta(days=10),
            max_uses=5
        )

    def test_is_valid(self):
        self.assertTrue(self.promo.is_valid())

    def test_str_method(self):
        self.assertEqual(str(self.promo), 'TEST10')

class ReviewModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='reviewer', password='123')
        self.country = Country.objects.create(name='Страна')
        self.city = City.objects.create(country=self.country, name='Город')
        self.resort = Resort.objects.create(
            name='Курорт',
            country=self.country,
            city=self.city,
            price_per_night_rub=Decimal('2000.00')
        )
        self.review = Review.objects.create(
            user=self.user,
            resort=self.resort,
            rating=5,
            text='Отлично!'
        )

    def test_review_creation(self):
        self.assertEqual(self.review.rating, 5)
        self.assertEqual(str(self.review), 'reviewer - Курорт')

class HikingRouteModelTest(TestCase):
    def setUp(self):
        self.country = Country.objects.create(name='Страна')
        self.route = HikingRoute.objects.create(
            name='Тестовый маршрут',
            country=self.country,
            description='Красивый маршрут',
            duration_hours=4,
            distance_km=12.5,
            difficulty='medium',
            start_point='Старт',
            end_point='Финиш'
        )

    def test_route_creation(self):
        self.assertEqual(self.route.name, 'Тестовый маршрут')
        self.assertEqual(self.route.distance_km, 12.5)

class ArticleModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='author', password='123')
        self.article = Article.objects.create(
            title='Тестовая статья',
            content='Содержание',
            author=self.user
        )

    def test_article_creation(self):
        self.assertEqual(self.article.title, 'Тестовая статья')
        self.assertEqual(self.article.slug, 'testovaya-statya')