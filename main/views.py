from django.shortcuts import render, redirect
from django.http import HttpRequest, HttpResponse, JsonResponse
from .models import Voting, Poll, PollOption

def edit_poll(request):
    if request.method == "POST":
        title = request.POST.get("title")
        description = request.POST.get("description")
        poll_type = request.POST.get("poll_type")
        start_date = request.POST.get("start_date")
        end_date = request.POST.get("end_date")
        options = request.POST.getlist("options[]")

        poll = Poll.objects.create(
            title=title,
            description=description,
            poll_type=poll_type,
            start_date=start_date or None,
            end_date=end_date or None,
        )

        for option in options:
            if option.strip():
                PollOption.objects.create(
                    poll=poll,
                    text=option
                )

        return redirect("edit_poll")

    return render(request, "edit_poll.html")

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

def main_page(request):
    votings = Voting.objects.all().order_by('-id')
    context = {'votings': votings}
    return render(request, "main_page.html", context)

#status = 'draft', если пользователь не сохранил голосование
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
                'message': f'Изменён статус голосования {voting_id} на {new_status}'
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
