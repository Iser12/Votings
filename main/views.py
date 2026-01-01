from django.shortcuts import render
from .models import Voting


def main_page(request):
    votings = Voting.objects.all().order_by('-id')
    context = {'votings': votings}
    return render(request, "main_page.html", context)

def add_voting(title, description):
    voting = Voting.objects.create(
        title=title,
        description=description,
        votes_count=0,
        status='active'
    )
    return voting

def add_vote(voting_id):
    try:
        voting = Voting.objects.get(id=voting_id)
        if voting.status == 'active':
            voting.votes_count += 1
            voting.save()
            return True
        else:
            return False
    except:
        return False

def change_description(voting_id, description):
    try:
        voting = Voting.objects.get(id=voting_id)
        if voting.status == 'active':
            voting.description = description
            voting.save()
            return True
        else:
            return False
    except:
        return False

def change_status(voting_id, new_status):
    if new_status in ['active', 'finished', 'draft']:
        try:
            voting = Voting.objects.get(id=voting_id)
            voting.status = new_status
            voting.save()
            return True
        except:
            return False
    else:
        return False
