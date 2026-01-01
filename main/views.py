from django.shortcuts import render
from .models import Voting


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
