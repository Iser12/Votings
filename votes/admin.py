from django.contrib import admin
from .models import Voting, Choice, Vote

# Простая админка для моделей
admin.site.register(Voting)
admin.site.register(Choice)
admin.site.register(Vote)