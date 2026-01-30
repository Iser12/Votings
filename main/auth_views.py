from __future__ import annotations

import json
import random
from datetime import timedelta

from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.http import HttpRequest, JsonResponse, HttpResponseNotAllowed
from django.shortcuts import render
from django.utils import timezone

from .forms import (
    RegisterForm,
    LoginForm,
    ProfileForm,
    PasswordResetRequestForm,
    PasswordResetConfirmForm,
    AvatarUploadForm,
)
from .models import PasswordResetCode


def _json_errors(form):
    errors = {}
    for field, err_list in form.errors.items():
        errors[field] = [str(e) for e in err_list]
    if form.non_field_errors():
        errors['__all__'] = [str(e) for e in form.non_field_errors()]
    return errors


def _get_request_data(request: HttpRequest):
    """Helper to get data from either JSON body or POST form data."""
    if request.content_type == 'application/json':
        try:
            return json.loads(request.body)
        except (json.JSONDecodeError, ValueError):
            return {}
    return request.POST


def login_page(request: HttpRequest):
    if request.user.is_authenticated:
        return render(request, 'auth/already_logged_in.html')
    return render(request, 'auth/login.html')


def register_page(request: HttpRequest):
    if request.user.is_authenticated:
        return render(request, 'auth/already_logged_in.html')
    return render(request, 'auth/register.html')


def password_reset_page(request: HttpRequest):
    return render(request, 'auth/password_reset_request.html')


def password_reset_confirm_page(request: HttpRequest):
    return render(request, 'auth/password_reset_confirm.html')


@login_required
def profile_page(request: HttpRequest):
    return render(request, 'profile.html')


def api_register(request: HttpRequest):
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    data = _get_request_data(request)
    form = RegisterForm(data)
    if not form.is_valid():
        return JsonResponse({'ok': False, 'errors': _json_errors(form)}, status=400)

    user = form.save()
    login(request, user)
    return JsonResponse({'ok': True})


def api_login(request: HttpRequest):
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    data = _get_request_data(request)
    form = LoginForm(data)
    if not form.is_valid():
        return JsonResponse({'ok': False, 'errors': _json_errors(form)}, status=400)

    login(request, form.cleaned_data['user'])
    return JsonResponse({'ok': True})


@login_required
def api_logout(request: HttpRequest):
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    logout(request)
    return JsonResponse({'ok': True})


@login_required
def api_profile(request: HttpRequest):
    if request.method == 'GET':
        p = request.user.profile
        avatar_url = p.avatar.url if p.avatar else ''
        return JsonResponse({
            'ok': True,
            'data': {
                'username': request.user.username,
                'first_name': request.user.first_name,
                'last_name': request.user.last_name,
                'email': request.user.email,
                'phone': p.phone,
                'avatar': avatar_url,
            }
        })

    if request.method == 'POST':
        data = _get_request_data(request)
        form = ProfileForm(data, instance=request.user.profile, user=request.user)
        if not form.is_valid():
            return JsonResponse({'ok': False, 'errors': _json_errors(form)}, status=400)
        form.save()
        return JsonResponse({'ok': True})

    return HttpResponseNotAllowed(['GET', 'POST'])


@login_required
def api_avatar_upload(request: HttpRequest):
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    form = AvatarUploadForm(request.POST, request.FILES)
    if not form.is_valid():
        return JsonResponse({'ok': False, 'errors': _json_errors(form)}, status=400)

    profile = request.user.profile
    profile.avatar = form.cleaned_data['avatar']
    profile.save()

    return JsonResponse({'ok': True, 'avatar': profile.avatar.url})


def api_password_reset_request(request: HttpRequest):
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    data = _get_request_data(request)
    form = PasswordResetRequestForm(data)
    if not form.is_valid():
        return JsonResponse({'ok': False, 'errors': _json_errors(form)}, status=400)

    email = form.cleaned_data['email']
    user = User.objects.filter(email__iexact=email).first()

    # Всегда ok=True — не палим, существует ли email
    if user:
        code = f"{random.randint(0, 999999):06d}"
        PasswordResetCode.objects.create(
            user=user,
            code=code,
            expires_at=timezone.now() + timedelta(minutes=15),
        )
        send_mail(
            subject='Код для сброса пароля',
            message=f'Ваш код для сброса пароля: {code}. Он действителен 15 минут.',
            from_email=None,
            recipient_list=[email],
        )

    return JsonResponse({'ok': True})


def api_password_reset_confirm(request: HttpRequest):
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    data = _get_request_data(request)
    form = PasswordResetConfirmForm(data)
    if not form.is_valid():
        return JsonResponse({'ok': False, 'errors': _json_errors(form)}, status=400)

    email = form.cleaned_data['email']
    code = form.cleaned_data['code']
    user = User.objects.filter(email__iexact=email).first()
    if not user:
        return JsonResponse({'ok': False, 'errors': {'__all__': ['Неверный email или код']}}, status=400)

    now = timezone.now()
    reset = (PasswordResetCode.objects
             .filter(user=user, code=code, is_used=False, expires_at__gt=now)
             .order_by('-created_at')
             .first())
    if not reset:
        return JsonResponse({'ok': False, 'errors': {'code': ['Код недействителен или истёк']}}, status=400)

    user.set_password(form.cleaned_data['new_password1'])
    user.save()
    reset.is_used = True
    reset.save(update_fields=['is_used'])

    return JsonResponse({'ok': True})