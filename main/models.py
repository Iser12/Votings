from django.db import models
from django.contrib.auth.models import User

from django.shortcuts import render


# Create your views here

class Poll(models.Model):
    """Базовая модель любого голосования."""

    class Status(models.TextChoices):
        DRAFT = 'draft', 'Черновик'
        ACTIVE = 'active', 'Активно'
        CLOSED = 'closed', 'Закрыто'

    owner = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='owned_polls'
    )

    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.DRAFT,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)

    can_anonymous = models.BooleanField(default=False)
    can_change_vote = models.BooleanField(default=False)
    max_choices = models.PositiveIntegerField(default=1)

    is_public = models.BooleanField(default=True)

    class Meta:
        indexes = [
            models.Index(fields=['status', 'end_time']),
            models.Index(fields=['owner', 'created_at']),
        ]

        ordering = ['-created_at']

    class PollType(models.TextChoices):
        SINGLE_CHOICE = 'single', 'Один вариант из списка'
        MULTIPLE_CHOICE = 'multiple', 'Несколько вариантов из списка'
        # DISCRETE_RANGE = 'discrete', 'Дискретный диапазон (1-5)'
        BIN_CHOICE = 'binary', 'Да/Нет'

    poll_type = models.CharField(
        max_length=10,
        choices=PollType.choices,
        default=PollType.SINGLE_CHOICE
    )


class Option(models.Model):
    """Основной класс варианта выбора"""

    poll = models.ForeignKey(
        Poll,
        on_delete=models.CASCADE,
        related_name='options'
    )

    text = models.CharField(max_length=50)
    # description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    value = models.IntegerField(
        null=True,
        blank=True,
    )

    # image = models.ImageField(
    #     upload_to='poll_options/',
    #     null=True,
    #     blank=True
    # )

    class Meta:
        ordering = ['created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['poll', 'text'],
                name='unique_option_per_poll'
            )
        ]


class Vote(models.Model):
    """Коасс связи голосований и пользователя"""

    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name='votes')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='votes')

    option = models.ForeignKey(
        Option,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='votes'
    )

    BINARY_CHOICES = [
        ('yes', 'Да'),
        ('no', 'Нет'),
    ]

    binary_choice = models.CharField(
        max_length=3,
        choices=BINARY_CHOICES,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['poll', 'user'],
                name='unique_user_vote_per_poll'
            )
        ]

    def __str__(self):
        if self.poll.poll_type == Poll.PollType.BINARY:
            return f"{self.user} → {dict(self.BINARY_CHOICES).get(self.binary_choice)}"
        return f"{self.user} → {self.option.text if self.option else '—'}"