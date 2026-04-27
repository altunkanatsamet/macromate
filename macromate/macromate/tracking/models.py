from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Food(models.Model):
    name = models.CharField(max_length=100, verbose_name="Besin Adı")
    calories = models.IntegerField(verbose_name="Kalori (100g)")
    protein = models.FloatField(default=0)
    carbs = models.FloatField(default=0)
    fat = models.FloatField(default=0)

    def __str__(self):
        return self.name

class MealEntry(models.Model):
    MEAL_TYPES = [
        ('KAH', 'Kahvaltı'),
        ('OGL', 'Öğle Yemeği'),
        ('AKS', 'Akşam Yemeği'),
        ('ARA', 'Ara Öğün'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    food = models.ForeignKey(Food, on_delete=models.CASCADE)
    meal_type = models.CharField(max_length=3, choices=MEAL_TYPES)
    amount_gr = models.PositiveIntegerField(default=100)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def total_calories(self):
        return (self.food.calories * self.amount_gr) / 100


class DailyLog(models.Model):
    user = models.ForeignKey(User, related_name='daily_logs', on_delete=models.CASCADE)
    date = models.DateField(default=timezone.localdate)
    daily_goal = models.PositiveIntegerField(default=2000)
    total_calories = models.PositiveIntegerField(default=0)
    total_protein = models.FloatField(default=0)
    total_carbs = models.FloatField(default=0)
    total_fat = models.FloatField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'date')
        ordering = ['-date']

    def __str__(self):
        return f"{self.user.username} - {self.date}"


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    daily_goal = models.IntegerField(default=2000)
    friends = models.ManyToManyField("self", blank=True)

    def __str__(self):
        return self.user.username

class Nudge(models.Model):
    sender = models.ForeignKey(User, related_name='sent_nudges', on_delete=models.CASCADE)
    receiver = models.ForeignKey(User, related_name='received_nudges', on_delete=models.CASCADE)
    connection = models.ForeignKey('SocialConnection', related_name='nudges', null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender.username} -> {self.receiver.username}"

class MealPackage(models.Model):
    user = models.ForeignKey(User, related_name='meal_packages', on_delete=models.CASCADE)
    name = models.CharField(max_length=100, verbose_name="Paket Adı")
    foods = models.ManyToManyField(Food, verbose_name="Paketteki Yemekler")

    def __str__(self):
        return self.name


class QuickAddPackage(models.Model):
    name = models.CharField(max_length=120)
    description = models.CharField(max_length=255, blank=True)
    foods = models.ManyToManyField(Food, related_name='quick_packages', blank=True)
    owner = models.ForeignKey(User, related_name='quick_packages', null=True, blank=True, on_delete=models.CASCADE)
    is_global = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class SocialConnection(models.Model):
    from_user = models.ForeignKey(User, related_name='outgoing_connections', on_delete=models.CASCADE)
    to_user = models.ForeignKey(User, related_name='incoming_connections', on_delete=models.CASCADE)
    is_accepted = models.BooleanField(default=True)
    nudge_count = models.PositiveIntegerField(default=0)
    last_nudged_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('from_user', 'to_user')

    def __str__(self):
        return f"{self.from_user.username} -> {self.to_user.username}"


class CampusMenu(models.Model):
    date = models.DateField(db_index=True)
    meal_type = models.CharField(max_length=3, choices=MealEntry.MEAL_TYPES)
    title = models.CharField(max_length=150)
    calories_estimate = models.PositiveIntegerField(default=500)
    protein_estimate = models.FloatField(default=20)
    carbs_estimate = models.FloatField(default=50)
    fat_estimate = models.FloatField(default=15)
    source_url = models.URLField(blank=True)
    source_label = models.CharField(max_length=120, default='Selcuk Universitesi Yemekhane')
    scraped_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['date', 'meal_type', 'title']
        unique_together = ('date', 'meal_type', 'title')

    def __str__(self):
        return f"{self.date} - {self.get_meal_type_display()} - {self.title}"