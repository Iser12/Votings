from django.http import HttpRequest
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from .forms import RegisterForm
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpRequest
from .models import Voting, Poll, PollOption
from django.db.models import Q
from votes.models import Voting as VotesVoting, Vote


def register_view(request):
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('login')
    return render(request, 'auth/register.html', {'form': form})


@login_required
def profile_view(request):
    return render(request, 'profile.html')


def api_profile(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'unauthorized'}, status=401)

    return JsonResponse({
        'username': request.user.username,
        'email': request.user.email
    })



def edit_poll(request: HttpRequest):
    """Старая учебная форма создания Poll (оставил как было, но без лишнего)."""
    if request.method == "POST":
        title = (request.POST.get("title") or "").strip()
        description = (request.POST.get("description") or "").strip()
        poll_type = (request.POST.get("poll_type") or "").strip()
        start_date = request.POST.get("start_date") or None
        end_date = request.POST.get("end_date") or None
        options = request.POST.getlist("options[]")

        poll = Poll.objects.create(
            title=title,
            description=description,
            poll_type=poll_type,
            start_date=start_date,
            end_date=end_date,
        )

        for option in options:
            option = (option or "").strip()
            if option:
                PollOption.objects.create(poll=poll, text=option)

        return redirect("edit_poll")

    return render(request, "edit_poll.html")



def results_link(request: HttpRequest):
    """Демо-страница результатов (как в исходнике)."""
    polls = [
        {
            "name": "Выбор операционной системы",
            "description": "Linux vs Windows",
            "status": "Завершено",
            "result": "Победитель",
        }
    ]

    return render(
        request=request,
        template_name="result.html",
        context={"polls": polls}
    )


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
    voting = VotesVoting.objects.get(id=voting_id)
    voting_title = voting.title
    voting_descrip = voting.description
    voting_total_votes = Vote.objects.filter(voting=voting).count()
    voting_created_date = voting.created_at
    voting_end_date = None  # no end_date in model
    voting_status = 'active' if voting.is_active else 'inactive'
    voting_author = voting.created_by.username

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


def main_page(request):
    votings = Voting.objects.all().order_by('-id')
    context = {'votings': votings}
    return render(request, "main_page.html", context)


# status = 'draft', если пользователь не сохранил голосование
def add_voting(title, description, status='active'):
    voting = Voting.objects.create(
        title=title,
        description=description,
        votes_count=0,
        status=status
    )
    return voting


def add_vote(voting_id):
    try:
        voting = Voting.objects.get(id=voting_id)
        if voting.status == 'active':
            voting.votes_count += 1
            voting.save()
            return {
                'success': True,
                'message': f'Добавлен голос к {voting_id}'
            }
        else:
            return {
                'success': False,
                'message': f'Голосование {voting_id} не активно'
            }
    except Voting.DoesNotExist:
        return {
            'success': False,
            'message': f'Голосование с ID {voting_id} не существует'
        }


def change_description(voting_id, description):
    try:
        voting = Voting.objects.get(id=voting_id)
        if voting.status == 'active':
            voting.description = description
            voting.save()
            return {
                'success': True,
                'message': f'Изменено описание к {voting_id}'
            }
        else:
            return {
                'success': False,
                'message': f'Голосование {voting_id} не активно'
            }
    except Voting.DoesNotExist:
        return {
            'success': False,
            'message': f'Голосование с ID {voting_id} не существует'
        }


def change_status(voting_id, new_status):
    if new_status in ['active', 'finished', 'draft']:
        try:
            voting = Voting.objects.get(id=voting_id)
            voting.status = new_status
            voting.save()
            return {
                'success': True,
                'message': (
                    f'Изменён статус голосования {voting_id} на {new_status}'
                )
            }
        except Voting.DoesNotExist:
            return {
                'success': False,
                'message': f'Голосование с ID {voting_id} не существует'
            }
    else:
        return {
            'success': False,
            'message': f'У голосования не может быть статуса {new_status}'
        }


def search_votings(request):
    query = request.GET.get('q', '')
    if query:
        votings = VotesVoting.objects.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        ).order_by('-created_at')
    else:
        votings = []
    
    return render(
        request,
        'search_results.html',
        {'votings': votings, 'query': query}
    )
