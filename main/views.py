from django.shortcuts import render
from .models import Voting


def main_page(request):
    votings = Voting.objects.all().oreder_by('-id')
    context = {'votings': votings}
    return render(request, "main_page.html", context)
