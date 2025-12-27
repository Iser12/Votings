from django.db import models
from django.conf import settings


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
        'polls.Poll',
        on_delete=models.CASCADE,
        related_name='complaints'
    )

    vote = models.ForeignKey(
        'polls.Vote',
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
