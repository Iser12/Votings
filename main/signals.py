from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import UserProfile

@receiver(post_save, sender=User)
def create_user_profile(sender, instance: User, created: bool, **kwargs):
    if created:
        try:
            UserProfile.objects.create(user=instance)
        except Exception:
            # При выполнении миграций таблица main_userprofile может ещё не существовать;
            # пропускаем создание профиля в таком случае — оно будет создано позже
            # (или можно выполнить `python manage.py migrate`).
            return
