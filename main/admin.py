# main/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import (
    Country, City, Attraction, MealType, Resort, ResortImage,
    HikingRoute, UserProfile, Booking, PromoCode, Review,
    Article, ChatMessage, Favorite
)

# Регистрация базовых моделей
@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ('name', 'capital', 'official_language', 'currency')
    search_fields = ('name', 'capital')
    prepopulated_fields = {'slug': ('name',)}
    list_filter = ('currency',)

@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ('name', 'country', 'population')
    list_filter = ('country',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Attraction)
class AttractionAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'type', 'entry_price', 'rating')
    list_filter = ('city__country', 'city', 'type')
    search_fields = ('name', 'address')
    raw_id_fields = ('city',)

@admin.register(MealType)
class MealTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'code')
    search_fields = ('name',)

@admin.register(Resort)
class ResortAdmin(admin.ModelAdmin):
    list_display = ('name', 'country', 'city', 'price_per_night_rub', 'rating', 'meal_type')
    list_filter = ('country', 'city', 'meal_type', 'rating')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    raw_id_fields = ('country', 'city', 'meal_type')
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'slug', 'country', 'city', 'description', 'includes')
        }),
        ('Цены и условия', {
            'fields': ('price_per_night_rub', 'min_nights', 'meal_type')
        }),
        ('Рейтинг и геолокация', {
            'fields': ('rating', 'latitude', 'longitude')
        }),
    )

@admin.register(ResortImage)
class ResortImageAdmin(admin.ModelAdmin):
    list_display = ('resort', 'image', 'order')
    list_filter = ('resort',)
    raw_id_fields = ('resort',)

@admin.register(HikingRoute)
class HikingRouteAdmin(admin.ModelAdmin):
    list_display = ('name', 'country', 'city', 'duration_hours', 'distance_km', 'difficulty')
    list_filter = ('country', 'difficulty')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'full_name', 'phone')
    search_fields = ('user__username', 'full_name', 'phone')
    raw_id_fields = ('user',)

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'resort', 'check_in', 'check_out', 'total_price', 'status')
    list_filter = ('status', 'check_in', 'check_out')
    search_fields = ('user__username', 'resort__name')
    raw_id_fields = ('user', 'resort', 'promo_code')
    date_hierarchy = 'created_at'

@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ('code', 'discount_percent', 'discount_amount', 'valid_from', 'valid_to', 'is_active', 'used_count')
    list_filter = ('is_active', 'valid_from')
    search_fields = ('code',)

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'resort', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('user__username', 'resort__name', 'text')
    raw_id_fields = ('user', 'resort')

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'country', 'author', 'published_at')
    list_filter = ('country', 'published_at')
    search_fields = ('title', 'content')
    prepopulated_fields = {'slug': ('title',)}
    raw_id_fields = ('country', 'author')
    date_hierarchy = 'published_at'

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('user', 'message', 'timestamp', 'is_read')
    list_filter = ('is_read', 'timestamp')
    search_fields = ('user__username', 'message')
    raw_id_fields = ('user',)

@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'content_type', 'object_id', 'created_at')
    list_filter = ('content_type', 'created_at')
    search_fields = ('user__username',)
    raw_id_fields = ('user',)