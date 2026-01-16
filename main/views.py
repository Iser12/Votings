from django.shortcuts import render, redirect
from django.http import HttpRequest, HttpResponse, JsonResponse
from .models import Voting


def profile_link(request: HttpRequest):
    return render(request=request, template_name="profile.html")

def results_link(request: HttpRequest):
    polls = [
        {
            "name": "Выбор операционной системы",
            "description": "Linux vs Windows",
            "status": "Завершено",
            "result": "Победитель",
        }
    ]

    return render(request=request,template_name="result.html",context={"polls": polls})

def voting_list(request):
    votings = Voting.objects.filter(is_active=True).order_by('-created_at')
    context = {
        'votings_list': votings,
    }
    return render(request, 'votings/voting_list.html', context)

def add_to_favorites(request, voting_id):
    if request.method == 'POST':
        from django.contrib import messages
        messages.success(request, 'Голосование добавлено в избранное')

    return redirect('voting_list')

def voting_detail(request, voting_id):
    voting_data = {
        'id': voting_id,
        'title': voting_title,
        'description': voting_descrip,
        'total_votes': voting_total_votes,
        'created_date': voting_created_date,
        'end_date': voting_end_date,
        'status': voting_status,
        'author': voting_author,
    }

    context = {
        'voting': voting_data,
    }
    return render(request, 'votings/voting_detail_simple.html', context)
