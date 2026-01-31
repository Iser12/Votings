from django.db import models
from django.contrib.auth.models import User

class Voting(models.Model):
    """Модель голосования"""
    title = models.CharField(max_length=200, verbose_name="Название")
    description = models.TextField(verbose_name="Описание", blank=True)
    
    TYPES = (
        ('yesno', 'Да/Нет'),
        ('single', 'Один вариант'),
        ('multiple', 'Несколько вариантов'),
        ('rating', 'Оценка (1-5)'),
    )
    voting_type = models.CharField(max_length=20, choices=TYPES)
    
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.title

class Choice(models.Model):
    """Вариант ответа"""
    voting = models.ForeignKey(Voting, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=200)
    
    def __str__(self):
        return self.text

class Vote(models.Model):
    """Голос"""
    voting = models.ForeignKey(Voting, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    voted_at = models.DateTimeField(auto_now_add=True)
    
    # Для разных типов голосований
    yesno_choice = models.CharField(
        max_length=10, 
        choices=[('yes', 'Да'), ('no', 'Нет')],
        blank=True
    )
    selected_choice = models.ForeignKey(
        Choice, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True
    )
    rating = models.IntegerField(null=True, blank=True)
    
    class Meta:
        unique_together = ['voting', 'user']
    
    #def __str__(self):
        #return f"{self.user.username} -> {self.voting.title}"
        #pass


class Favorite(models.Model):
    """Модель для избранных голосований"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    voting = models.ForeignKey('Voting', on_delete=models.CASCADE, verbose_name="Голосование")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Добавлено")

    class Meta:
        unique_together = ['user', 'voting']
        verbose_name = "Избранное"
        verbose_name_plural = "Избранные"

    def __str__(self):
        return f"{self.user.username} - {self.voting.title}"
