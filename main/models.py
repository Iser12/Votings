from django.db import models
from django.contrib.auth.models import User
from django.conf import settings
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


class Complaint(models.Model):
    """
    Жалоба пользователя на голосование или голос
    """

    class Status(models.TextChoices):
        NEW = 'new', 'Новая'
        IN_REVIEW = 'in_review', 'На рассмотрении'
        RESOLVED = 'resolved', 'Решена'
        REJECTED = 'rejected', 'Отклонена'

    class Reason(models.TextChoices):
        SPAM = 'spam', 'Спам'
        OFFENSIVE = 'offensive', 'Оскорбления'
        FRAUD = 'fraud', 'Накрутка / мошенничество'
        OTHER = 'other', 'Другое'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='complaints'
    )

    poll = models.ForeignKey(
        'main.Poll',
        on_delete=models.CASCADE,
        related_name='complaints'
    )

    vote = models.ForeignKey(
        'main.Vote',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='complaints'
    )

    reason = models.CharField(
        max_length=20,
        choices=Reason.choices
    )

    comment = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['poll', 'status']),
        ]

    def __str__(self):
        target = f"vote #{self.vote_id}" if self.vote else f"poll #{self.poll_id}"
        return f"Complaint ({self.status}) by {self.user} on {target}"

class Voting(models.Model):
    voting_choices = (
        ('active', 'Активное'),
        ('finished', 'Завершено'),
        ('draft', 'Черновик'),
    )

    title = models.CharField('Название')
    description = models.TextField('Описание')
    votes_count = models.PositiveIntegerField('Количество голосов', default=0)
    status = models.CharField(
        'Статус',
        choices=voting_choices,
        default='draft'
    )

    def __str__(self):
        return self.title
