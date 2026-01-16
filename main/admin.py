from django.contrib import admin
from .models import Complaint, Poll, Option, Vote
from .models import *
from .models import Voting


admin.site.register(Voting)
admin.site.register(Poll)
admin.site.register(Option)
admin.site.register(Vote)


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'poll',
        'vote',
        'reason',
        'status',
        'created_at',
    )

    list_filter = (
        'status',
        'reason',
        'poll',
    )

    search_fields = (
        'user__username',
        'poll__title',
        'comment',
    )

    ordering = ('-created_at',)

    readonly_fields = (
        'created_at',
        'updated_at',
    )

    fieldsets = (
        ('Основная информация', {
            'fields': ('user', 'poll', 'vote')
        }),
        ('Суть жалобы', {
            'fields': ('reason', 'comment')
        }),
        ('Модерация', {
            'fields': ('status',)
        }),
        ('Время', {
            'fields': ('created_at', 'updated_at')
        }),
    )
