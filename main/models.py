from django.db import models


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
