# main/urls.py
from django.urls import path
from . import views

app_name = 'main'

urlpatterns = [
    # Главная
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),

    # Аутентификация
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),

    # Страны
    path('countries/', views.country_list, name='country_list'),
    path('country/<slug:slug>/', views.country_detail, name='country_detail'),

    # Города
    path('city/<slug:slug>/', views.city_detail, name='city_detail'),

    # Достопримечательности
    path('attraction/<int:pk>/', views.attraction_detail, name='attraction_detail'),

    # Курорты
    path('resorts/', views.resort_list, name='resort_list'),
    path('resort/compare/', views.compare_resorts, name='compare_resorts'),  # <-- выше динамического
    path('resort/<slug:slug>/', views.resort_detail, name='resort_detail'),
    path('resort/<slug:slug>/book/', views.book_resort, name='book_resort'),
    path('resort/<slug:slug>/add_review/', views.add_resort_review, name='add_resort_review'),
    path('resort/calendar/<int:resort_id>/', views.resort_calendar, name='resort_calendar'),

    # Бронирования
    path('bookings/', views.my_bookings, name='my_bookings'),
    path('booking/<int:pk>/', views.booking_detail, name='booking_detail'),
    path('booking/<int:pk>/cancel/', views.cancel_booking, name='cancel_booking'),
    path('booking/<int:pk>/pdf/', views.booking_pdf, name='booking_pdf'),

    # Промокоды
    path('apply_promo/', views.apply_promo, name='apply_promo'),

    # Пешие маршруты
    path('routes/', views.hiking_route_list, name='route_list'),
    path('route/<slug:slug>/', views.hiking_route_detail, name='route_detail'),

    # Избранное
    path('favorites/', views.favorites_list, name='favorites_list'),
    path('favorites/add/', views.add_to_favorites, name='add_to_favorites'),
    path('favorites/remove/', views.remove_from_favorites, name='remove_from_favorites'),

    # Отзывы
    path('reviews/', views.review_list, name='review_list'),

    # Блог
    path('blog/', views.article_list, name='article_list'),
    path('blog/<slug:slug>/', views.article_detail, name='article_detail'),

    # Чат (простой виджет, страница чата)
    path('chat/', views.chat_page, name='chat_page'),
    path('chat/send/', views.send_message, name='send_message'),
    path('chat/messages/', views.get_messages, name='get_messages'),

    # API для карты (получение курортов в радиусе)
    path('api/nearby-resorts/', views.nearby_resorts, name='nearby_resorts'),

    # Поиск
    path('search/', views.search, name='search'),

    path('map/', views.map_view, name='map'),
    path('autocomplete/', views.autocomplete, name='autocomplete'),
]