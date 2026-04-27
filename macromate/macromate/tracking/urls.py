from django.urls import path
from . import views

# namespace eklemek iyidir, 'tracking:dashboard' şeklinde çağırırsın
app_name = 'tracking' 

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('social/', views.social_feed, name='social_feed'),
    path('nudge/<int:friend_id>/', views.send_nudge, name='send_nudge'),
    path('add-package/<int:package_id>/', views.add_package_to_meal, name='add_package_to_meal'),
    path('search-food/', views.search_food, name='search_food'),
    path('add-meal-ajax/', views.add_meal_ajax, name='add_meal_ajax'),
    path('quick-package-ajax/', views.add_quick_package_ajax, name='add_quick_package_ajax'),
    path('campus-menu-ajax/', views.add_campus_menu_ajax, name='add_campus_menu_ajax'),
    path('update-goal-ajax/', views.update_daily_goal_ajax, name='update_goal_ajax'),
]