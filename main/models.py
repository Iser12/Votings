from __future__ import annotations

from django.conf import settings
from django.contrib.auth.models import User
from django.db import models


class Voting(models.Model):
    """Учебная модель голосования из app `main`.

    ВАЖНО: в app `votes` есть отдельная модель Voting — это другой блок.
    """

    voting_choices = (
        ('active', 'Активное'),
        ('finished', 'Завершено'),
        ('draft', 'Черновик'),
    )

    title = models.CharField('Название', max_length=200)
    description = models.TextField('Описание')
    votes_count = models.PositiveIntegerField('Количество голосов', default=0)
    status = models.CharField('Статус', choices=voting_choices, default='draft', max_length=20)

    def __str__(self) -> str:
        return self.title


class Poll(models.Model):
    """Базовая модель голосования (используется в edit_poll)."""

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
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)

    can_anonymous = models.BooleanField(default=False)
    can_change_vote = models.BooleanField(default=False)
    max_choices = models.PositiveIntegerField(default=1)

    is_public = models.BooleanField(default=True)

    class Meta:
        indexes = [
            models.Index(fields=['status', 'end_date']),
            models.Index(fields=['owner', 'created_at']),
        ]
        ordering = ['-created_at']

    class PollType(models.TextChoices):
        SINGLE_CHOICE = 'single', 'Один вариант из списка'
        MULTIPLE_CHOICE = 'multiple', 'Несколько вариантов из списка'
        BIN_CHOICE = 'binary', 'Да/Нет'

    poll_type = models.CharField(
        max_length=10,
        choices=PollType.choices,
        default=PollType.SINGLE_CHOICE
    )

    def __str__(self) -> str:
        return self.title


class PollOption(models.Model):
    """Вариант ответа для Poll."""

    poll = models.ForeignKey(
        Poll,
        on_delete=models.CASCADE,
        related_name='options'
    )

    text = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

    value = models.IntegerField(null=True, blank=True)

    class Meta:
        ordering = ['created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['poll', 'text'],
                name='unique_option_per_poll'
            )
        ]

    def __str__(self) -> str:
        return self.text


class Vote(models.Model):
    """Голос пользователя в Poll."""

    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name='votes')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='votes')

    option = models.ForeignKey(
        PollOption,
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

    def __str__(self) -> str:
        if self.poll.poll_type == Poll.PollType.BIN_CHOICE:
            mapping = dict(self.BINARY_CHOICES)
            return f"{self.user} → {mapping.get(self.binary_choice, '—')}"
        return f"{self.user} → {self.option.text if self.option else '—'}"


class Complaint(models.Model):
    """Жалоба пользователя на голосование или голос."""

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

    reason = models.CharField(max_length=20, choices=Reason.choices)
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

    def __str__(self) -> str:
        target = f"vote #{self.vote_id}" if self.vote else f"poll #{self.poll_id}"
        return f"Complaint ({self.status}) by {self.user} on {target}"


class UserProfile(models.Model):
    """Расширение профиля пользователя (аватар, телефон и т.д.)."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=32, blank=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)

    def __str__(self) -> str:
        return f"Profile of {self.user.username}"


class PasswordResetCode(models.Model):
    """Одноразовый код для сброса пароля (двухшаговый флоу)."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='password_reset_codes')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)

    class Meta:
        indexes = [
            models.Index(fields=['user', 'code', 'is_used']),
            models.Index(fields=['expires_at']),
        ]

    def __str__(self) -> str:
        return f"ResetCode({self.user.username}, used={self.is_used})"
