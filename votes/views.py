from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Voting, Vote, Choice, Favorite
import traceback


def available_votings(request):
    votings = Voting.objects.filter(is_active=True).order_by('-created_at')
    if request.user.is_authenticated:
        favorite_ids = Favorite.objects.filter(user=request.user).values_list('voting_id', flat=True)
        for voting in votings:
            voting.is_favorite = voting.id in favorite_ids
    else:
        for voting in votings:
            voting.is_favorite = False

    context = {
        'votings_list': votings,
    }
    return render(request, 'votes/available_voting.html', context)

def home(request):
    """Главная страница со списком голосований"""
    try:
        votings = Voting.objects.all().order_by('-created_at')
        print(f"DEBUG: votings query: {votings.query}")
        return render(request, 'votes/home.html', {'votings': votings})
    except Exception as e:
        from django.http import HttpResponse
        return HttpResponse(f"ОШИБКА: {str(e)}<br><pre>{traceback.format_exc()}</pre>")

def voting_detail(request, voting_id):
    """Страница голосования"""
    voting = get_object_or_404(Voting, id=voting_id)
    
    already_voted = False
    
    results = None
    if voting.voting_type == 'yesno':
        votes = Vote.objects.filter(voting=voting)
        results = {
            'yes': votes.filter(yesno_choice='yes').count(),
            'no': votes.filter(yesno_choice='no').count(),
            'total': votes.count()
        }
    
    return render(request, 'votes/voting_detail.html', {
        'voting': voting,
        'already_voted': already_voted,
        'results': results
    })

def vote(request, voting_id):
    """Обработка голоса"""
    if request.method != 'POST':
        return redirect('votes:voting_detail', voting_id=voting_id)
    
    voting = get_object_or_404(Voting, id=voting_id)
    
    # Получаем анонимного пользователя
    anon_user, _ = User.objects.get_or_create(
        username='anonymous',
        defaults={'is_active': False}
    )
    
    # Обработка в зависимости от типа
    if voting.voting_type == 'yesno':
        choice = request.POST.get('choice')
        if choice in ['yes', 'no']:
            Vote.objects.create(
                voting=voting,
                user=anon_user,
                yesno_choice=choice
            )
    
    elif voting.voting_type == 'single':
        choice_id = request.POST.get('choice')
        try:
            choice = Choice.objects.get(id=choice_id, voting=voting)
            Vote.objects.create(
                voting=voting,
                user=anon_user,
                selected_choice=choice
            )
        except (Choice.DoesNotExist, ValueError):
            messages.error(request, 'Выберите вариант')
    
    elif voting.voting_type == 'multiple':
        choice_ids = request.POST.getlist('choices')  # ← getlist для чекбоксов
        if choice_ids:
            # Создаём голос
            vote_obj = Vote.objects.create(voting=voting, user=anon_user)
            # Находим первый выбранный вариант (для упрощения)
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
                user=anon_user,
                rating=int(rating)
            )
    
    messages.success(request, 'Ваш голос учтён!')
    return redirect('votes:voting_detail', voting_id=voting_id)

def create_voting(request):
    """Создание нового голосования"""
    if request.method == 'POST':
        # Получаем данные
        title = request.POST.get('title', '').strip()
        voting_type = request.POST.get('voting_type', '').strip()
        description = request.POST.get('description', '').strip()
        choices_text = request.POST.get('choices', '').strip()
        
        # Простая валидация
        if not title:
            messages.error(request, 'Введите название голосования')
        elif not voting_type:
            messages.error(request, 'Выберите тип голосования')
        else:
            # Получаем пользователя
            from django.contrib.auth.models import User
            admin_user, _ = User.objects.get_or_create(
                username='admin',
                defaults={'is_active': True}
            )
            
            # Создаём голосование
            voting = Voting.objects.create(
                title=title,
                description=description,
                voting_type=voting_type,
                created_by=admin_user
            )
            
            # Создаём варианты если нужно и если есть
            if voting_type in ['single', 'multiple'] and choices_text:
                for line in choices_text.split('\n'):
                    text = line.strip()
                    if text:  # только не пустые строки
                        Choice.objects.create(voting=voting, text=text)
            
            messages.success(request, f'Голосование "{title}" создано!')
            return redirect('votes:voting_detail', voting_id=voting.id)
    
    # Показываем форму
    return render(request, 'votes/create_voting.html')
def edit_voting(request, voting_id):
    """Редактирование голосования"""
    voting = get_object_or_404(Voting, id=voting_id)
    
    if request.method == 'POST':
        # Получаем данные из формы
        title = request.POST.get('title', '').strip()
        voting_type = request.POST.get('voting_type', '').strip()
        description = request.POST.get('description', '').strip()
        choices_text = request.POST.get('choices', '').strip()
        
        # Валидация
        if not title:
            messages.error(request, 'Введите название голосования')
        elif not voting_type:
            messages.error(request, 'Выберите тип голосования')
        elif voting_type in ['single', 'multiple'] and not choices_text:
            messages.error(request, 'Для этого типа нужно добавить варианты')
        else:
            # Обновляем голосование
            voting.title = title
            voting.description = description
            voting.voting_type = voting_type
            voting.save()
            
            # Обновляем варианты если нужно
            if voting_type in ['single', 'multiple']:
                # Удаляем старые варианты
                voting.choices.all().delete()
                
                # Создаём новые
                if choices_text:
                    for line in choices_text.split('\n'):
                        text = line.strip()
                        if text:
                            Choice.objects.create(voting=voting, text=text)
            else:
                # Для yesno и rating удаляем варианты если были
                voting.choices.all().delete()
            
            messages.success(request, 'Голосование обновлено!')
            return redirect('votes:voting_detail', voting_id=voting.id)
    
    # Для GET запроса - показываем форму с текущими данными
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
def favorites(request, voting_id):
    """Добавление/удаление из избранного"""
    if request.method == 'POST':
        voting = get_object_or_404(Voting, id=voting_id)

        # Проверяем, есть ли уже в избранном
        favorite_exists = Favorite.objects.filter(user=request.user, voting=voting).exists()

        if favorite_exists:
            # Удаляем из избранного
            Favorite.objects.filter(user=request.user, voting=voting).delete()
            messages.success(request, 'Голосование удалено из избранного')
        else:
            # Добавляем в избранное
            Favorite.objects.create(user=request.user, voting=voting)
            messages.success(request, 'Голосование добавлено в избранное')

    return redirect('available_votings')