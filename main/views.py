# main/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Avg
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.template.loader import render_to_string
from datetime import date, datetime, timedelta
from decimal import Decimal
import json

from .models import (
    Country, City, Attraction, Resort, ResortImage, HikingRoute,
    UserProfile, Booking, PromoCode, Review, Article, ChatMessage, Favorite,
    MealType
)
from .forms import (
    UserRegistrationForm, UserProfileForm, ReviewForm,
    BookingForm, PromoCodeApplyForm
)

# ---------- Аутентификация ----------
def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('main:home')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки.')
    else:
        form = UserRegistrationForm()
    return render(request, 'main/register.html', {'form': form})

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            next_url = request.GET.get('next', 'main:home')
            return redirect(next_url)
        else:
            messages.error(request, 'Неверное имя пользователя или пароль.')
    return render(request, 'main/login.html')

def user_logout(request):
    logout(request)
    messages.info(request, 'Вы вышли из системы.')
    return redirect('main:home')

@login_required
def profile(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    favorites = Favorite.objects.filter(user=request.user).select_related('content_type')
    return render(request, 'main/profile.html', {
        'profile': request.user.profile,
        'bookings': bookings,
        'favorites': favorites,
    })

@login_required
def edit_profile(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль обновлён.')
            return redirect('main:profile')
    else:
        form = UserProfileForm(instance=profile)
    return render(request, 'main/edit_profile.html', {'form': form})

# ---------- Главная ----------
def home(request):
    countries = Country.objects.all()[:6]
    resorts = Resort.objects.all().order_by('-rating')[:6]
    articles = Article.objects.filter(published_at__lte=timezone.now()).order_by('-published_at')[:3]
    return render(request, 'main/home.html', {
        'countries': countries,
        'resorts': resorts,
        'articles': articles,
    })

def about(request):
    return render(request, 'main/about.html')

# ---------- Страны и города ----------
def country_list(request):
    countries = Country.objects.all()
    return render(request, 'main/country_list.html', {'countries': countries})

def country_detail(request, slug):
    country = get_object_or_404(Country, slug=slug)
    cities = City.objects.filter(country=country)
    resorts = Resort.objects.filter(country=country)[:6]
    routes = HikingRoute.objects.filter(country=country)[:6]
    articles = Article.objects.filter(country=country, published_at__lte=timezone.now())[:3]
    return render(request, 'main/country_detail.html', {
        'country': country,
        'cities': cities,
        'resorts': resorts,
        'routes': routes,
        'articles': articles,
    })

def city_detail(request, slug):
    city = get_object_or_404(City, slug=slug)
    attractions = Attraction.objects.filter(city=city)
    resorts = Resort.objects.filter(city=city)
    return render(request, 'main/city_detail.html', {
        'city': city,
        'attractions': attractions,
        'resorts': resorts,
    })

def attraction_detail(request, pk):
    attraction = get_object_or_404(Attraction, pk=pk)
    reviews = attraction.reviews.all()  # если есть связь
    return render(request, 'main/attraction_detail.html', {
        'attraction': attraction,
        'reviews': reviews,
    })

# ---------- Курорты ----------
def resort_list(request):
    resorts = Resort.objects.all()
    # Фильтрация
    country_id = request.GET.get('country')
    if country_id:
        resorts = resorts.filter(country_id=country_id)
    meal_code = request.GET.get('meal')
    if meal_code:
        resorts = resorts.filter(meal_type__code=meal_code)
    price_min = request.GET.get('price_min')
    if price_min:
        resorts = resorts.filter(price_per_night_rub__gte=price_min)
    price_max = request.GET.get('price_max')
    if price_max:
        resorts = resorts.filter(price_per_night_rub__lte=price_max)
    rating = request.GET.get('rating')
    if rating:
        resorts = resorts.filter(rating__gte=rating)
    # Поиск
    q = request.GET.get('q')
    if q:
        resorts = resorts.filter(Q(name__icontains=q) | Q(country__name__icontains=q))
    # Сортировка
    sort = request.GET.get('sort', '-rating')
    resorts = resorts.order_by(sort)
    # Пагинация
    paginator = Paginator(resorts, 9)
    page = request.GET.get('page')
    page_obj = paginator.get_page(page)
    countries = Country.objects.all()
    meal_types = MealType.objects.all()
    return render(request, 'main/resort_list.html', {
        'page_obj': page_obj,
        'countries': countries,
        'meal_types': meal_types,
        'selected_country': country_id,
        'selected_meal': meal_code,
        'selected_price_min': price_min,
        'selected_price_max': price_max,
        'selected_rating': rating,
        'sort': sort,
        'query': q,
    })

def resort_detail(request, slug):
    resort = get_object_or_404(Resort, slug=slug)
    images = ResortImage.objects.filter(resort=resort)
    reviews = Review.objects.filter(resort=resort).order_by('-created_at')
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
    is_favorite = False
    if request.user.is_authenticated:
        from django.contrib.contenttypes.models import ContentType
        ct = ContentType.objects.get_for_model(Resort)
        is_favorite = Favorite.objects.filter(user=request.user, content_type=ct, object_id=resort.id).exists()

    # Получаем занятые даты (все брони, кроме отменённых)
    bookings = Booking.objects.filter(resort=resort, status__in=['pending', 'confirmed'])
    booked_dates = set()
    for b in bookings:
        current = b.check_in
        while current <= b.check_out:
            booked_dates.add(current)
            current += timedelta(days=1)
    booked_dates = sorted(booked_dates)

    return render(request, 'main/resort_detail.html', {
        'resort': resort,
        'images': images,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'is_favorite': is_favorite,
        'booked_dates': booked_dates,         # <-- добавлена эта переменная
    })

@login_required
def book_resort(request, slug):
    resort = get_object_or_404(Resort, slug=slug)
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            check_in = form.cleaned_data['check_in']
            check_out = form.cleaned_data['check_out']
            guests = form.cleaned_data['guests']
            # Проверка пересечения с существующими бронями (простейшая)
            if Booking.objects.filter(resort=resort, check_in__lt=check_out, check_out__gt=check_in).exclude(status='cancelled').exists():
                messages.error(request, 'Выбранные даты заняты. Пожалуйста, выберите другие.')
                return redirect('main:resort_detail', slug=slug)
            nights = (check_out - check_in).days
            total = resort.price_per_night_rub * nights
            booking = Booking.objects.create(
                user=request.user,
                resort=resort,
                check_in=check_in,
                check_out=check_out,
                guests=guests,
                total_price=total
            )
            messages.success(request, 'Бронирование создано! Ожидайте подтверждения.')
            return redirect('main:booking_detail', pk=booking.id)
    else:
        form = BookingForm()
    return render(request, 'main/book_resort.html', {'form': form, 'resort': resort})

@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'main/my_bookings.html', {'bookings': bookings})

@login_required
def booking_detail(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    return render(request, 'main/booking_detail.html', {'booking': booking})

@login_required
def cancel_booking(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    if booking.status in ['pending', 'confirmed']:
        booking.status = 'cancelled'
        booking.save()
        messages.success(request, 'Бронирование отменено.')
    else:
        messages.error(request, 'Невозможно отменить бронирование.')
    return redirect('main:my_bookings')

def booking_pdf(request, pk):
    return HttpResponse("PDF generation temporarily disabled", status=501)

# ---------- Промокоды ----------
@login_required
@require_POST
def apply_promo(request):
    form = PromoCodeApplyForm(request.POST)
    if form.is_valid():
        code = form.cleaned_data['code']
        try:
            promo = PromoCode.objects.get(code=code.upper())
            if promo.is_valid():
                request.session['promo_code'] = promo.code
                request.session['promo_discount'] = float(promo.discount_percent or promo.discount_amount)
                messages.success(request, f'Промокод {code} применён!')
            else:
                messages.error(request, 'Промокод недействителен.')
        except PromoCode.DoesNotExist:
            messages.error(request, 'Промокод не найден.')
    return redirect(request.META.get('HTTP_REFERER', 'main:home'))

# ---------- Отзывы ----------
@login_required
def add_resort_review(request, slug):
    resort = get_object_or_404(Resort, slug=slug)
    if Review.objects.filter(user=request.user, resort=resort).exists():
        messages.error(request, 'Вы уже оставили отзыв на этот курорт.')
        return redirect('main:resort_detail', slug=slug)
    if request.method == 'POST':
        form = ReviewForm(request.POST, request.FILES)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.resort = resort
            review.save()
            # Обновляем средний рейтинг курорта
            avg = Review.objects.filter(resort=resort).aggregate(Avg('rating'))['rating__avg']
            resort.rating = avg or 0
            resort.save()
            messages.success(request, 'Отзыв добавлен!')
            return redirect('main:resort_detail', slug=slug)
    else:
        form = ReviewForm()
    return render(request, 'main/add_review.html', {'form': form, 'resort': resort})

def review_list(request):
    reviews = Review.objects.all().order_by('-created_at')[:20]
    return render(request, 'main/review_list.html', {'reviews': reviews})

# ---------- Избранное ----------
@login_required
def favorites_list(request):
    favorites = Favorite.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'main/favorites.html', {'favorites': favorites})

@login_required
@require_POST
def add_to_favorites(request):
    obj_type = request.POST.get('obj_type')
    obj_id = request.POST.get('obj_id')
    from django.contrib.contenttypes.models import ContentType
    model_map = {
        'resort': Resort,
        'country': Country,
        'city': City,
        'attraction': Attraction,
        'route': HikingRoute,
    }
    model = model_map.get(obj_type)
    if not model:
        return JsonResponse({'success': False, 'error': 'Неверный тип'})
    obj = get_object_or_404(model, pk=obj_id)
    ct = ContentType.objects.get_for_model(model)
    favorite, created = Favorite.objects.get_or_create(
        user=request.user, content_type=ct, object_id=obj_id
    )
    if created:
        return JsonResponse({'success': True, 'action': 'added'})
    else:
        favorite.delete()
        return JsonResponse({'success': True, 'action': 'removed'})

@login_required
@require_POST
def remove_from_favorites(request):
    fav_id = request.POST.get('fav_id')
    favorite = get_object_or_404(Favorite, id=fav_id, user=request.user)
    favorite.delete()
    return JsonResponse({'success': True})

# ---------- Пешие маршруты ----------
def hiking_route_list(request):
    routes = HikingRoute.objects.all()
    country_id = request.GET.get('country')
    if country_id:
        routes = routes.filter(country_id=country_id)
    difficulty = request.GET.get('difficulty')
    if difficulty:
        routes = routes.filter(difficulty=difficulty)
    paginator = Paginator(routes, 12)
    page = request.GET.get('page')
    page_obj = paginator.get_page(page)
    countries = Country.objects.all()
    return render(request, 'main/route_list.html', {
        'page_obj': page_obj,
        'countries': countries,
        'selected_country': country_id,
        'selected_difficulty': difficulty,
    })

def hiking_route_detail(request, slug):
    route = get_object_or_404(HikingRoute, slug=slug)
    return render(request, 'main/route_detail.html', {'route': route})

# ---------- Блог ----------
def article_list(request):
    articles = Article.objects.filter(published_at__lte=timezone.now()).order_by('-published_at')
    paginator = Paginator(articles, 10)
    page = request.GET.get('page')
    page_obj = paginator.get_page(page)
    return render(request, 'main/article_list.html', {'page_obj': page_obj})

def article_detail(request, slug):
    article = get_object_or_404(Article, slug=slug, published_at__lte=timezone.now())
    return render(request, 'main/article_detail.html', {'article': article})

# ---------- Чат ----------
def chat_page(request):
    # Получаем все сообщения, отсортированные по времени (старые сверху)
    messages_qs = ChatMessage.objects.all().order_by('timestamp')
    # Ограничиваем количество последних 50 сообщений (но уже после выполнения запроса)
    messages = list(messages_qs)[-50:]  # последние 50
    return render(request, 'main/chat.html', {'messages': messages})
@login_required
@require_POST
def send_message(request):
    text = request.POST.get('message')
    if text:
        ChatMessage.objects.create(user=request.user, message=text)
        return JsonResponse({'success': True})
    return JsonResponse({'success': False})

@login_required
def get_messages(request):
    last_id = request.GET.get('last_id', 0)
    messages = ChatMessage.objects.filter(id__gt=last_id).order_by('timestamp')
    data = [{'id': m.id, 'user': m.user.username, 'message': m.message, 'timestamp': m.timestamp.strftime('%H:%M')} for m in messages]
    return JsonResponse(data, safe=False)

# ---------- API для карты ----------
def nearby_resorts(request):
    lat = request.GET.get('lat')
    lng = request.GET.get('lng')
    radius = request.GET.get('radius', 50)  # км
    if not lat or not lng:
        return JsonResponse({'error': 'No coordinates'}, status=400)
    # Приблизительный расчёт (в реальности лучше использовать PostGIS)
    # Для простоты – фильтрация по странам? Можно просто вернуть все курорты с координатами
    resorts = Resort.objects.filter(latitude__isnull=False, longitude__isnull=False)
    # Здесь можно добавить вычисление расстояния, но для демонстрации вернём все
    data = [{'id': r.id, 'name': r.name, 'lat': r.latitude, 'lng': r.longitude, 'url': r.get_absolute_url()} for r in resorts]
    return JsonResponse(data, safe=False)

# ---------- Сравнение курортов ----------
def compare_resorts(request):
    if request.method == 'POST':
        ids = request.POST.get('ids', '')
        resort_ids = [int(i) for i in ids.split(',') if i.isdigit()]
        resorts = Resort.objects.filter(id__in=resort_ids)
        data = [{
            'id': r.id,
            'name': r.name,
            'country': r.country.name,
            'price': float(r.price_per_night_rub),
            'rating': r.rating,
            'meal': r.meal_type.name if r.meal_type else '',
            'min_nights': r.min_nights,
            'description': r.description[:200]
        } for r in resorts]
        return JsonResponse({'success': True, 'resorts': data})
    return render(request, 'main/compare_resorts.html')
# ---------- Календарь доступных дат ----------
def resort_calendar(request, resort_id):
    resort = get_object_or_404(Resort, pk=resort_id)
    # Возвращаем занятые даты (для FullCalendar)
    bookings = Booking.objects.filter(resort=resort, status__in=['pending', 'confirmed'])
    events = []
    for b in bookings:
        # Для простоты – показываем занятыми весь диапазон
        current = b.check_in
        while current <= b.check_out:
            events.append({
                'title': 'Занято',
                'start': current.isoformat(),
                'allDay': True,
                'color': '#dc3545'
            })
            current += timedelta(days=1)
    return JsonResponse(events, safe=False)

# ---------- Поиск ----------
def search(request):
    query = request.GET.get('q', '')
    resorts = Resort.objects.filter(Q(name__icontains=query) | Q(country__name__icontains=query) | Q(city__name__icontains=query))
    routes = HikingRoute.objects.filter(Q(name__icontains=query) | Q(country__name__icontains=query))
    articles = Article.objects.filter(Q(title__icontains=query) | Q(content__icontains=query), published_at__lte=timezone.now())
    return render(request, 'main/search.html', {
        'query': query,
        'resorts': resorts[:5],
        'routes': routes[:5],
        'articles': articles[:5],
    })


def map_view(request):
    resorts = Resort.objects.filter(latitude__isnull=False, longitude__isnull=False)

    # Фильтрация по стране
    country_id = request.GET.get('country')
    if country_id:
        resorts = resorts.filter(country_id=country_id)

    # Фильтрация по цене
    price_min = request.GET.get('price_min')
    if price_min:
        resorts = resorts.filter(price_per_night_rub__gte=price_min)
    price_max = request.GET.get('price_max')
    if price_max:
        resorts = resorts.filter(price_per_night_rub__lte=price_max)

    # Подготовка данных для карты
    resorts_data = []
    for r in resorts:
        resorts_data.append({
            'id': r.id,
            'name': r.name,
            'country': r.country.name,
            'price': str(r.price_per_night_rub),
            'lat': r.latitude,
            'lng': r.longitude,
            'url': r.get_absolute_url(),
        })

    resorts_json = json.dumps(resorts_data)
    countries = Country.objects.all()

    return render(request, 'main/map.html', {
        'resorts_json': resorts_json,
        'countries': countries,
        'selected_country': country_id,
        'selected_price_min': price_min,
        'selected_price_max': price_max,
    })

# main/views.py – добавить функцию
def autocomplete(request):
    query = request.GET.get('q', '')
    results = []
    if query:
        # Поиск курортов
        resorts = Resort.objects.filter(name__icontains=query)[:5]
        for r in resorts:
            results.append({'type': 'resort', 'name': r.name, 'url': r.get_absolute_url()})
        # Поиск стран
        countries = Country.objects.filter(name__icontains=query)[:3]
        for c in countries:
            results.append({'type': 'country', 'name': c.name, 'url': c.get_absolute_url()})
    return JsonResponse(results, safe=False)

