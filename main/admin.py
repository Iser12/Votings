from django.contrib import admin
from .models import Complaint, Poll, PollOption, Vote, Voting


admin.site.register(Voting)
admin.site.register(Vote)


class PollOptionInline(admin.TabularInline):
    model = PollOption
    extra = 1

@admin.register(Poll)
class PollAdmin(admin.ModelAdmin):
    list_display = ("title", "poll_type", "start_date", "end_date", "created_at")
    inlines = [PollOptionInline]


@admin.register(PollOption)
class PollOptionAdmin(admin.ModelAdmin):
    list_display = ("text", "poll")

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
