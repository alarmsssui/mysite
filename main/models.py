from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.urls import reverse
from django.utils.text import slugify
from unidecode import unidecode
from decimal import Decimal
from django.db.models.signals import post_save
from django.dispatch import receiver
# ------------------------------------------------------------
# Страны и города (базовые сущности)
# ------------------------------------------------------------
class Country(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название страны")
    slug = models.SlugField(unique=True)
    capital = models.CharField(max_length=100, verbose_name="Столица")
    official_language = models.CharField(max_length=100, verbose_name="Официальный язык")
    currency = models.CharField(max_length=50, verbose_name="Валюта")
    timezone = models.CharField(max_length=50, verbose_name="Часовой пояс")
    description = models.TextField(verbose_name="Описание")
    image = models.ImageField(upload_to='countries/', blank=True, null=True)

    class Meta:
        verbose_name = "Страна"
        verbose_name_plural = "Страны"
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(unidecode(self.name))
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('main:country_detail', args=[self.slug])

class City(models.Model):
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='cities')
    name = models.CharField(max_length=100, verbose_name="Название города")
    slug = models.SlugField()
    description = models.TextField(verbose_name="Описание")
    population = models.CharField(max_length=50, blank=True)

    class Meta:
        unique_together = ('country', 'slug')
        verbose_name = "Город"
        verbose_name_plural = "Города"

    def __str__(self):
        return f"{self.name}, {self.country.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(unidecode(self.name))
        super().save(*args, **kwargs)

# ------------------------------------------------------------
# Достопримечательности
# ------------------------------------------------------------
class Attraction(models.Model):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='attractions')
    name = models.CharField(max_length=200, verbose_name="Название")
    type = models.CharField(max_length=100, verbose_name="Тип")
    description = models.TextField(verbose_name="Описание")
    address = models.TextField(verbose_name="Адрес")
    working_hours = models.CharField(max_length=200, verbose_name="Часы работы")
    entry_price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    rating = models.FloatField(default=0.0)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    image = models.ImageField(upload_to='attractions/', blank=True, null=True)

    class Meta:
        verbose_name = "Достопримечательность"
        verbose_name_plural = "Достопримечательности"

    def __str__(self):
        return self.name

# ------------------------------------------------------------
# Типы питания для курортов
# ------------------------------------------------------------
class MealType(models.Model):
    name = models.CharField(max_length=50, verbose_name="Тип питания")
    code = models.CharField(max_length=10, unique=True)  # ro, hb, fb, ai, ai+

    def __str__(self):
        return self.name

# ------------------------------------------------------------
# Курорты
# ------------------------------------------------------------
class Resort(models.Model):
    name = models.CharField(max_length=200, verbose_name="Название курорта")
    slug = models.SlugField(unique=True)
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='resorts')
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='resorts')
    description = models.TextField(verbose_name="Описание")
    includes = models.TextField(verbose_name="Что включено")
    price_per_night_rub = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена за ночь (₽)")
    min_nights = models.PositiveIntegerField(default=1, verbose_name="Минимальное количество ночей")
    rating = models.FloatField(default=0.0, verbose_name="Рейтинг")
    meal_type = models.ForeignKey(MealType, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Тип питания")
    latitude = models.FloatField(null=True, blank=True, verbose_name="Широта")
    longitude = models.FloatField(null=True, blank=True, verbose_name="Долгота")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Курорт"
        verbose_name_plural = "Курорты"
        ordering = ['-rating']

    def __str__(self):
        return f"{self.name} ({self.country.name})"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(unidecode(self.name))
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('main:resort_detail', args=[self.slug])

# Галерея изображений для курорта
class ResortImage(models.Model):
    resort = models.ForeignKey(Resort, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='resorts/')
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

# ------------------------------------------------------------
# Туристические маршруты (пешие)
# ------------------------------------------------------------
class HikingRoute(models.Model):
    DIFFICULTY_CHOICES = [
        ('easy', 'Лёгкий'),
        ('medium', 'Средний'),
        ('hard', 'Сложный'),
    ]
    name = models.CharField(max_length=200, verbose_name="Название маршрута")
    slug = models.SlugField(unique=True)
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='routes')
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='routes', null=True, blank=True)
    description = models.TextField(verbose_name="Описание")
    duration_hours = models.PositiveIntegerField(verbose_name="Длительность (часы)")
    distance_km = models.FloatField(verbose_name="Расстояние (км)")
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='medium')
    start_point = models.CharField(max_length=200, verbose_name="Точка старта")
    end_point = models.CharField(max_length=200, verbose_name="Точка финиша")
    image = models.ImageField(upload_to='routes/', blank=True, null=True)
    # main/models.py – добавить в класс HikingRoute
    start_lat = models.FloatField(null=True, blank=True, verbose_name="Широта старта")
    start_lng = models.FloatField(null=True, blank=True, verbose_name="Долгота старта")
    end_lat = models.FloatField(null=True, blank=True, verbose_name="Широта финиша")
    end_lng = models.FloatField(null=True, blank=True, verbose_name="Долгота финиша")

    class Meta:
        verbose_name = "Маршрут"
        verbose_name_plural = "Маршруты"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(unidecode(self.name))
        super().save(*args, **kwargs)
class RouteImage(models.Model):
    route = models.ForeignKey(HikingRoute, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='routes/')
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
# ------------------------------------------------------------
# Пользователи (расширение)
# ------------------------------------------------------------
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    full_name = models.CharField(max_length=150, verbose_name="ФИО")
    phone = models.CharField(max_length=20, blank=True, verbose_name="Телефон")
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)

    class Meta:
        verbose_name = "Профиль"
        verbose_name_plural = "Профили"

    def __str__(self):
        return self.full_name or self.user.username

# ------------------------------------------------------------
# Бронирования курортов
# ------------------------------------------------------------
class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Ожидает подтверждения'),
        ('confirmed', 'Подтверждено'),
        ('cancelled', 'Отменено'),
        ('completed', 'Завершено'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    resort = models.ForeignKey(Resort, on_delete=models.CASCADE, related_name='bookings')
    check_in = models.DateField(verbose_name="Дата заезда")
    check_out = models.DateField(verbose_name="Дата выезда")
    guests = models.PositiveIntegerField(default=1, verbose_name="Количество гостей")
    total_price = models.DecimalField(max_digits=10, decimal_places=2, editable=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    promo_code = models.ForeignKey('PromoCode', on_delete=models.SET_NULL, null=True, blank=True)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Бронь #{self.id} - {self.user.username} - {self.resort.name}"

    def save(self, *args, **kwargs):
        nights = (self.check_out - self.check_in).days
        self.total_price = self.resort.price_per_night_rub * nights - self.discount
        super().save(*args, **kwargs)

    @property
    def nights(self):
        return (self.check_out - self.check_in).days

# ------------------------------------------------------------
# Промокоды и скидки
# ------------------------------------------------------------
class PromoCode(models.Model):
    code = models.CharField(max_length=50, unique=True)
    discount_percent = models.PositiveIntegerField(default=0, verbose_name="Скидка %")
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Фиксированная скидка")
    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()
    max_uses = models.PositiveIntegerField(default=1)
    used_count = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def is_valid(self):
        now = timezone.now()
        return self.is_active and self.valid_from <= now <= self.valid_to and self.used_count < self.max_uses

    def __str__(self):
        return self.code

# ------------------------------------------------------------
# Отзывы с возможностью фото
# ------------------------------------------------------------
class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    resort = models.ForeignKey(Resort, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    text = models.TextField(verbose_name="Текст отзыва")
    photo = models.ImageField(upload_to='review_photos/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'resort')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.resort.name}"

# ------------------------------------------------------------
# Блог (статьи)
# ------------------------------------------------------------
class Article(models.Model):
    title = models.CharField(max_length=200, verbose_name="Заголовок")
    slug = models.SlugField(unique=True)
    content = models.TextField(verbose_name="Содержание")
    image = models.ImageField(upload_to='blog/', blank=True, null=True)
    country = models.ForeignKey(Country, on_delete=models.SET_NULL, null=True, blank=True, related_name='articles')
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    published_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-published_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(unidecode(self.title))
        super().save(*args, **kwargs)

# ------------------------------------------------------------
# Онлайн-чат (модель для сообщений, WebSocket настраивается отдельно)
# ------------------------------------------------------------
class ChatMessage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_messages')
    message = models.TextField(verbose_name="Сообщение")
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f"{self.user.username}: {self.message[:50]}"

# ------------------------------------------------------------
# Избранное (GenericForeignKey)
# ------------------------------------------------------------
from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation
from django.contrib.contenttypes.models import ContentType

class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'content_type', 'object_id')

    def __str__(self):
        return f"{self.user.username} -> {self.content_object}"


# ========== СИГНАЛЫ ДЛЯ АВТОМАТИЧЕСКОГО СОЗДАНИЯ ПРОФИЛЯ ==========
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()