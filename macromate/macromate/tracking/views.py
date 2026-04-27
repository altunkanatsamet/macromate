from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib import messages
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.db.models import Q
from datetime import timedelta
import json
from .models import (
    MealEntry,
    UserProfile,
    Nudge,
    MealPackage,
    Food,
    DailyLog,
    QuickAddPackage,
    SocialConnection,
    CampusMenu,
)

# Create your views here.

def _serialize_entry(entry):
    return {
        'id': entry.id,
        'food_name': entry.food.name,
        'amount_gr': entry.amount_gr,
        'calories': round(entry.total_calories),
    }


def _serialize_quick_package(package):
    return {
        'id': package.id,
        'name': package.name,
        'foods': [food.name for food in package.foods.all()],
    }


def _daily_log_for_user(user, target_date):
    profile, _ = UserProfile.objects.get_or_create(user=user)
    daily_log, created = DailyLog.objects.get_or_create(
        user=user,
        date=target_date,
        defaults={'daily_goal': profile.daily_goal},
    )
    if created and profile.daily_goal != daily_log.daily_goal:
        daily_log.daily_goal = profile.daily_goal
        daily_log.save(update_fields=['daily_goal', 'updated_at'])
    return daily_log


def _meal_totals_for_day(user, target_date):
    daily_entries = MealEntry.objects.filter(
        user=user,
        created_at__date=target_date,
    ).select_related('food')

    meals = {
        'KAH': [],
        'OGL': [],
        'AKS': [],
        'ARA': [],
    }
    totals = {
        'calories': 0,
        'protein': 0.0,
        'carbs': 0.0,
        'fat': 0.0,
    }

    for entry in daily_entries:
        meals[entry.meal_type].append(entry)
        totals['calories'] += entry.total_calories
        totals['protein'] += (entry.food.protein * entry.amount_gr) / 100
        totals['carbs'] += (entry.food.carbs * entry.amount_gr) / 100
        totals['fat'] += (entry.food.fat * entry.amount_gr) / 100

    return meals, totals


def _friends_data_for_user(user):
    outgoing = SocialConnection.objects.filter(
        from_user=user,
        is_accepted=True,
    ).select_related('to_user')
    incoming = SocialConnection.objects.filter(
        to_user=user,
        is_accepted=True,
    ).select_related('from_user')
    today = timezone.now().date()
    friends_data = []
    seen_ids = set()

    for connection in list(outgoing) + list(incoming):
        friend_user = connection.to_user if connection.from_user == user else connection.from_user
        if friend_user.id in seen_ids:
            continue
        seen_ids.add(friend_user.id)
        friend_log = _daily_log_for_user(friend_user, today)
        entries = MealEntry.objects.filter(
            user=friend_user,
            created_at__date=today,
        ).select_related('food')
        total_cals = sum(entry.total_calories for entry in entries)
        goal = friend_log.daily_goal
        percent = (total_cals / goal * 100) if goal > 0 else 0
        behind_target = percent < 65
        friends_data.append({
            'user': friend_user,
            'total_calories': round(total_cals),
            'goal': goal,
            'percent': round(percent),
            'capped_percent': round(min(percent, 100)),
            'needs_nudge': percent < 50,
            'nudge_count': connection.nudge_count,
            'behind_target': behind_target,
            'status_text': 'Makrolari doldur!' if behind_target else 'Harika gidiyor',
        })

    user_profile, _ = UserProfile.objects.get_or_create(user=user)
    for friend_profile in user_profile.friends.exclude(user__id__in=seen_ids):
        friend_user = friend_profile.user
        friend_log = _daily_log_for_user(friend_user, today)
        entries = MealEntry.objects.filter(
            user=friend_user,
            created_at__date=today,
        ).select_related('food')
        total_cals = sum(entry.total_calories for entry in entries)
        goal = friend_log.daily_goal
        percent = (total_cals / goal * 100) if goal > 0 else 0
        behind_target = percent < 65
        friends_data.append({
            'user': friend_user,
            'total_calories': round(total_cals),
            'goal': goal,
            'percent': round(percent),
            'capped_percent': round(min(percent, 100)),
            'needs_nudge': percent < 50,
            'nudge_count': 0,
            'behind_target': behind_target,
            'status_text': 'Makrolari doldur!' if behind_target else 'Harika gidiyor',
        })

    return friends_data


def _build_dashboard_context(user):
    today = timezone.now().date()
    meals, totals = _meal_totals_for_day(user, today)
    daily_log = _daily_log_for_user(user, today)
    daily_goal = daily_log.daily_goal

    goal_percentage = 0
    if daily_goal > 0:
        goal_percentage = round((totals['calories'] / daily_goal) * 100)

    capped_percentage = min(goal_percentage, 100)
    rounded_totals = {
        'calories': round(totals['calories']),
        'protein': round(totals['protein'], 1),
        'carbs': round(totals['carbs'], 1),
        'fat': round(totals['fat'], 1),
    }
    macro_total = max(rounded_totals['protein'] + rounded_totals['carbs'] + rounded_totals['fat'], 1)
    macro_percentages = {
        'protein': round((rounded_totals['protein'] / macro_total) * 100),
        'carbs': round((rounded_totals['carbs'] / macro_total) * 100),
        'fat': round((rounded_totals['fat'] / macro_total) * 100),
    }

    daily_log.total_calories = rounded_totals['calories']
    daily_log.total_protein = rounded_totals['protein']
    daily_log.total_carbs = rounded_totals['carbs']
    daily_log.total_fat = rounded_totals['fat']
    daily_log.save(update_fields=['total_calories', 'total_protein', 'total_carbs', 'total_fat', 'updated_at'])

    quick_packages = QuickAddPackage.objects.filter(
        Q(owner=user) | Q(is_global=True)
    ).prefetch_related('foods').distinct()

    if not quick_packages.exists():
        quick_packages = [
            QuickAddPackage.objects.create(name='Sporcu Kahvaltisi', description='Yulaf + Muz + Yumurta', owner=user),
            QuickAddPackage.objects.create(name='Yurt Menusu', description='Noodle + Ayran', owner=user),
        ]

    campus_menus = CampusMenu.objects.filter(date=today, is_active=True).order_by('meal_type', 'title')
    weekly_logs = []
    for day_offset in range(6, -1, -1):
        date_value = today - timedelta(days=day_offset)
        log = DailyLog.objects.filter(user=user, date=date_value).first()
        weekly_logs.append({
            'date_label': date_value.strftime('%a'),
            'calories': log.total_calories if log else 0,
            'goal': log.daily_goal if log else daily_goal,
        })

    return {
        'today': today,
        'meals': meals,
        'totals': rounded_totals,
        'daily_goal': daily_goal,
        'goal_percentage': goal_percentage,
        'capped_percentage': capped_percentage,
        'remaining_calories': max(0, daily_goal - rounded_totals['calories']),
        'packages': MealPackage.objects.filter(user=user),
        'quick_packages': quick_packages,
        'campus_menus': campus_menus,
        'macro_percentages': macro_percentages,
        'weekly_logs': weekly_logs,
        'friends_data_preview': _friends_data_for_user(user)[:5],
    }


@login_required
def dashboard(request):
    context = _build_dashboard_context(request.user)
    return render(request, 'tracking/dashboard.html', context)

@login_required
def social_feed(request):
    friends_data = _friends_data_for_user(request.user)
    return render(request, 'tracking/social.html', {'friends_data': friends_data})

@login_required
def send_nudge(request, friend_id):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Geçersiz istek'}, status=400)

    friend = get_object_or_404(User, id=friend_id)
    connection, _ = SocialConnection.objects.get_or_create(from_user=request.user, to_user=friend)
    connection.nudge_count += 1
    connection.last_nudged_at = timezone.now()
    connection.save(update_fields=['nudge_count', 'last_nudged_at'])
    Nudge.objects.create(sender=request.user, receiver=friend, connection=connection)
    success_message = f"{friend.username} dürtüldü!"

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success', 'message': success_message})

    messages.success(request, success_message)
    return redirect('tracking:social_feed')

@login_required
def add_package_to_meal(request, package_id):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            meal_type = data.get('meal_type', 'OGL')
        except json.JSONDecodeError:
            meal_type = 'OGL'
            
        package = get_object_or_404(MealPackage, id=package_id, user=request.user)
        
        for food in package.foods.all():
            MealEntry.objects.create(
                user=request.user,
                food=food,
                meal_type=meal_type,
            )
        return JsonResponse({'status': 'success', 'message': f"'{package.name}' paketi başarıyla eklendi!"})
    return JsonResponse({'status': 'error', 'message': 'Geçersiz istek'}, status=400)


@login_required
def search_food(request):
    query = request.GET.get('q', '').strip()
    if len(query) < 2:
        return JsonResponse({'results': []})

    foods = Food.objects.filter(name__icontains=query).order_by('name')[:12]
    results = [{
        'id': food.id,
        'name': food.name,
        'calories': food.calories,
        'protein': food.protein,
        'carbs': food.carbs,
        'fat': food.fat,
    } for food in foods]
    return JsonResponse({'results': results})


@login_required
def add_meal_ajax(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Geçersiz istek'}, status=400)

    try:
        data = json.loads(request.body)
        food_id = int(data.get('food_id'))
        amount_gr = int(data.get('amount_gr', 100))
        meal_type = data.get('meal_type', 'OGL')
    except (TypeError, ValueError, json.JSONDecodeError):
        return JsonResponse({'status': 'error', 'message': 'Eksik veya hatalı veri.'}, status=400)

    if amount_gr <= 0:
        return JsonResponse({'status': 'error', 'message': 'Gramaj sıfırdan büyük olmalı.'}, status=400)

    valid_meal_types = {choice[0] for choice in MealEntry.MEAL_TYPES}
    if meal_type not in valid_meal_types:
        return JsonResponse({'status': 'error', 'message': 'Geçersiz öğün tipi.'}, status=400)

    food = get_object_or_404(Food, id=food_id)
    entry = MealEntry.objects.create(
        user=request.user,
        food=food,
        meal_type=meal_type,
        amount_gr=amount_gr,
    )

    context = _build_dashboard_context(request.user)
    meal_payload = {key: [_serialize_entry(item) for item in value] for key, value in context['meals'].items()}

    return JsonResponse({
        'status': 'success',
        'message': f'{food.name} eklendi.',
        'entry': _serialize_entry(entry),
        'totals': context['totals'],
        'daily_goal': context['daily_goal'],
        'goal_percentage': context['goal_percentage'],
        'capped_percentage': context['capped_percentage'],
        'remaining_calories': context['remaining_calories'],
        'macro_percentages': context['macro_percentages'],
        'meals': meal_payload,
    })


@login_required
def add_quick_package_ajax(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Geçersiz istek'}, status=400)
    try:
        data = json.loads(request.body)
        package_id = int(data.get('package_id'))
        meal_type = data.get('meal_type', 'OGL')
    except (TypeError, ValueError, json.JSONDecodeError):
        return JsonResponse({'status': 'error', 'message': 'Eksik veya hatalı veri.'}, status=400)

    package = get_object_or_404(QuickAddPackage, id=package_id)
    for food in package.foods.all():
        MealEntry.objects.create(user=request.user, food=food, meal_type=meal_type, amount_gr=100)

    context = _build_dashboard_context(request.user)
    meal_payload = {key: [_serialize_entry(item) for item in value] for key, value in context['meals'].items()}
    return JsonResponse({
        'status': 'success',
        'message': f'{package.name} eklendi.',
        'totals': context['totals'],
        'daily_goal': context['daily_goal'],
        'remaining_calories': context['remaining_calories'],
        'macro_percentages': context['macro_percentages'],
        'meals': meal_payload,
    })


@login_required
def add_campus_menu_ajax(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Geçersiz istek'}, status=400)
    try:
        data = json.loads(request.body)
        campus_menu_id = int(data.get('campus_menu_id'))
        meal_type = data.get('meal_type', 'OGL')
    except (TypeError, ValueError, json.JSONDecodeError):
        return JsonResponse({'status': 'error', 'message': 'Eksik veya hatalı veri.'}, status=400)

    campus_item = get_object_or_404(CampusMenu, id=campus_menu_id, is_active=True)
    meal_type = meal_type if meal_type in {choice[0] for choice in MealEntry.MEAL_TYPES} else campus_item.meal_type
    food, _ = Food.objects.get_or_create(
        name=f"Kampus: {campus_item.title}",
        defaults={
            'calories': campus_item.calories_estimate,
            'protein': campus_item.protein_estimate,
            'carbs': campus_item.carbs_estimate,
            'fat': campus_item.fat_estimate,
        },
    )
    MealEntry.objects.create(user=request.user, food=food, meal_type=meal_type, amount_gr=100)

    context = _build_dashboard_context(request.user)
    meal_payload = {key: [_serialize_entry(item) for item in value] for key, value in context['meals'].items()}
    return JsonResponse({
        'status': 'success',
        'message': 'Bugun yemekhanede yedim kaydi eklendi.',
        'totals': context['totals'],
        'daily_goal': context['daily_goal'],
        'remaining_calories': context['remaining_calories'],
        'macro_percentages': context['macro_percentages'],
        'meals': meal_payload,
    })


@login_required
def update_daily_goal_ajax(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Geçersiz istek'}, status=400)

    try:
        data = json.loads(request.body)
        new_goal = int(data.get('daily_goal'))
    except (TypeError, ValueError, json.JSONDecodeError):
        return JsonResponse({'status': 'error', 'message': 'Hedef değeri geçersiz.'}, status=400)

    if new_goal < 800:
        return JsonResponse({'status': 'error', 'message': 'Hedef en az 800 olmalı.'}, status=400)

    today = timezone.now().date()
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    profile.daily_goal = new_goal
    profile.save(update_fields=['daily_goal'])

    daily_log = _daily_log_for_user(request.user, today)
    daily_log.daily_goal = new_goal
    daily_log.save(update_fields=['daily_goal', 'updated_at'])

    context = _build_dashboard_context(request.user)
    return JsonResponse({
        'status': 'success',
        'message': 'Günlük hedef güncellendi.',
        'totals': context['totals'],
        'daily_goal': context['daily_goal'],
        'goal_percentage': context['goal_percentage'],
        'remaining_calories': context['remaining_calories'],
        'macro_percentages': context['macro_percentages'],
    })
