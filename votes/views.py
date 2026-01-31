from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count
from .models import Voting, Vote, Choice, Favorite
import traceback


def available_votings(request):
    """Главная страница со списком голосований"""
    votings = Voting.objects.filter(is_active=True).order_by('-created_at')
    
    # Аннотируем количество голосов для каждого голосования
    votings = votings.annotate(votes_count=Count('vote'))
    
    # Проверяем избранное для авторизованных пользователей
    if request.user.is_authenticated:
        favorite_ids = Favorite.objects.filter(user=request.user).values_list('voting_id', flat=True)
        for voting in votings:
            voting.is_favorite = voting.id in favorite_ids
    else:
        for voting in votings:
            voting.is_favorite = False

    context = {
        'votings_list': votings,  # Используем votings_list вместо votings
    }
    return render(request, 'votes/available_voting.html', context)  # Измените на available_voting.html


def home(request):
    """Альтернативная главная страница"""
    return redirect('votes:available_votings')


@login_required
def voting_detail(request, voting_id):
    """Страница голосования"""
    voting = get_object_or_404(Voting, id=voting_id)
    
    # Проверяем, голосовал ли пользователь
    has_voted = Vote.objects.filter(voting=voting, user=request.user).exists()

    # Результаты для отображения (по типу)
    results = None

    if voting.voting_type == 'yesno':
        votes = Vote.objects.filter(voting=voting)
        results = {
            'yes': votes.filter(yesno_choice='yes').count(),
            'no': votes.filter(yesno_choice='no').count(),
            'total': votes.count()
        }

    elif voting.voting_type in ['single', 'multiple']:
        results = []
        for c in voting.choices.all():
            results.append({'text': c.text, 'count': Vote.objects.filter(voting=voting, selected_choice=c).count()})

    elif voting.voting_type == 'rating':
        qs = Vote.objects.filter(voting=voting, rating__isnull=False)
        total = qs.count()
        avg = round(sum(v.rating for v in qs) / total, 2) if total else None
        results = {'avg': avg, 'total': total}

    return render(request, 'votes/voting_detail.html', {
        'voting': voting,
        'results': results,
        'has_voted': has_voted
    })


@login_required
def vote(request, voting_id):
    """Обработка голоса"""
    if request.method != 'POST':
        return redirect('votes:voting_detail', voting_id=voting_id)
    
    voting = get_object_or_404(Voting, id=voting_id)
    user = request.user
    
    # Проверяем, голосовал ли пользователь уже
    if Vote.objects.filter(voting=voting, user=user).exists():
        messages.warning(request, 'Вы уже голосовали в этом опросе!')
        return redirect('votes:voting_detail', voting_id=voting_id)
    
    # Обработка в зависимости от типа
    if voting.voting_type == 'yesno':
        choice = request.POST.get('choice')
        if choice in ['yes', 'no']:
            Vote.objects.create(
                voting=voting,
                user=user,
                yesno_choice=choice
            )
    
    elif voting.voting_type == 'single':
        choice_id = request.POST.get('choice')
        try:
            choice = Choice.objects.get(id=choice_id, voting=voting)
            Vote.objects.create(
                voting=voting,
                user=user,
                selected_choice=choice
            )
        except (Choice.DoesNotExist, ValueError):
            messages.error(request, 'Выберите вариант')
    
    elif voting.voting_type == 'multiple':
        choice_ids = request.POST.getlist('choices')
        if choice_ids:
            vote_obj = Vote.objects.create(voting=voting, user=user)
            try:
                first_choice = Choice.objects.get(id=choice_ids[0], voting=voting)
                vote_obj.selected_choice = first_choice
                vote_obj.save()
            except (Choice.DoesNotExist, ValueError):
                pass
    
    elif voting.voting_type == 'rating':
        rating = request.POST.get('rating')
        if rating and rating.isdigit() and 1 <= int(rating) <= 5:
            Vote.objects.create(
                voting=voting,
                user=user,
                rating=int(rating)
            )
    
    messages.success(request, 'Ваш голос учтён!')
    return redirect('votes:voting_detail', voting_id=voting_id)


@login_required
def create_voting(request):
    """Создание нового голосования"""
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        voting_type = request.POST.get('voting_type', '').strip()
        description = request.POST.get('description', '').strip()
        choices_text = request.POST.get('choices', '').strip()
        
        if not title:
            messages.error(request, 'Введите название голосования')
        elif not voting_type:
            messages.error(request, 'Выберите тип голосования')
        else:
            voting = Voting.objects.create(
                title=title,
                description=description,
                voting_type=voting_type,
                created_by=request.user
            )
            
            if voting_type in ['single', 'multiple'] and choices_text:
                for line in choices_text.split('\n'):
                    text = line.strip()
                    if text:
                        Choice.objects.create(voting=voting, text=text)
            
            messages.success(request, f'Голосование "{title}" создано!')
            return redirect('votes:voting_detail', voting_id=voting.id)
    
    return render(request, 'votes/create_voting.html')


@login_required
def edit_voting(request, voting_id):
    """Редактирование голосования"""
    voting = get_object_or_404(Voting, id=voting_id)
    
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        voting_type = request.POST.get('voting_type', '').strip()
        description = request.POST.get('description', '').strip()
        choices_text = request.POST.get('choices', '').strip()
        
        if not title:
            messages.error(request, 'Введите название голосования')
        elif not voting_type:
            messages.error(request, 'Выберите тип голосования')
        elif voting_type in ['single', 'multiple'] and not choices_text:
            messages.error(request, 'Для этого типа нужно добавить варианты')
        else:
            voting.title = title
            voting.description = description
            voting.voting_type = voting_type
            voting.save()
            
            if voting_type in ['single', 'multiple']:
                voting.choices.all().delete()
                
                if choices_text:
                    for line in choices_text.split('\n'):
                        text = line.strip()
                        if text:
                            Choice.objects.create(voting=voting, text=text)
            else:
                voting.choices.all().delete()
            
            messages.success(request, 'Голосование обновлено!')
            return redirect('votes:voting_detail', voting_id=voting.id)
    
    choices_for_form = ''
    if voting.voting_type in ['single', 'multiple']:
        choices_for_form = '\n'.join([c.text for c in voting.choices.all()])
    
    context = {
        'voting': voting,
        'is_edit': True,
        'choices_text': choices_for_form,
    }
    
    return render(request, 'votes/create_voting.html', context)


@login_required
def toggle_favorite(request, voting_id):
    """Добавление/удаление из избранного (переключение)"""
    if request.method == 'POST':
        voting = get_object_or_404(Voting, id=voting_id)

        # Проверяем, есть ли уже в избранном
        favorite = Favorite.objects.filter(user=request.user, voting=voting).first()

        if favorite:
            # Удаляем из избранного
            favorite.delete()
            messages.success(request, f'"{voting.title}" удалено из избранного')
        else:
            # Добавляем в избранное
            Favorite.objects.create(user=request.user, voting=voting)
            messages.success(request, f'"{voting.title}" добавлено в избранное')

    # Возвращаем на предыдущую страницу
    referer = request.META.get('HTTP_REFERER')
    if referer:
        return redirect(referer)
    else:
        return redirect('votes:available_votings')