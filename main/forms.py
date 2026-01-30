from __future__ import annotations

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError

from .models import UserProfile


class RegisterForm(forms.ModelForm):
    password1 = forms.CharField(widget=forms.PasswordInput, min_length=8)
    password2 = forms.CharField(widget=forms.PasswordInput, min_length=8)

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']

    def clean_email(self):
        email = (self.cleaned_data.get('email') or '').strip().lower()
        if not email:
            raise ValidationError('Email обязателен')
        if User.objects.filter(email=email).exists():
            raise ValidationError('Пользователь с таким email уже существует')
        return email

    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get('password1'), cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Пароли не совпадают')
        return cleaned

    def save(self, commit=True):
        user: User = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
            # Создаём профиль пользователя, если он ещё не создан
            try:
                UserProfile.objects.get(user=user)
            except UserProfile.DoesNotExist:
                UserProfile.objects.create(user=user)
        return user


class LoginForm(forms.Form):
    username_or_email = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)

    def clean(self):
        cleaned = super().clean()
        login = (cleaned.get('username_or_email') or '').strip()
        password = cleaned.get('password')
        user = None

        if login and password:
            if '@' in login:
                try:
                    username = User.objects.get(email__iexact=login).username
                except User.DoesNotExist:
                    username = None
            else:
                username = login

            if username:
                user = authenticate(username=username, password=password)

        if not user:
            raise ValidationError('Неверный логин или пароль')

        cleaned['user'] = user
        return cleaned


class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(required=False)
    last_name = forms.CharField(required=False)
    email = forms.EmailField(required=True)

    class Meta:
        model = UserProfile
        fields = ['phone']

    def __init__(self, *args, **kwargs):
        self.user: User = kwargs.pop('user')
        super().__init__(*args, **kwargs)
        self.fields['first_name'].initial = self.user.first_name
        self.fields['last_name'].initial = self.user.last_name
        self.fields['email'].initial = self.user.email

    def clean_email(self):
        email = (self.cleaned_data.get('email') or '').strip().lower()
        if User.objects.filter(email=email).exclude(id=self.user.id).exists():
            raise ValidationError('Этот email уже занят')
        return email

    def save(self, commit=True):
        profile: UserProfile = super().save(commit=False)
        self.user.first_name = self.cleaned_data.get('first_name', '').strip()
        self.user.last_name = self.cleaned_data.get('last_name', '').strip()
        self.user.email = self.cleaned_data.get('email', '').strip().lower()
        if commit:
            self.user.save()
            profile.user = self.user
            profile.save()
        return profile


class PasswordResetRequestForm(forms.Form):
    email = forms.EmailField()

    def clean_email(self):
        return (self.cleaned_data['email'] or '').strip().lower()


class PasswordResetConfirmForm(forms.Form):
    email = forms.EmailField()
    code = forms.CharField(min_length=6, max_length=6)
    new_password1 = forms.CharField(widget=forms.PasswordInput, min_length=8)
    new_password2 = forms.CharField(widget=forms.PasswordInput, min_length=8)

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('new_password1') and cleaned.get('new_password2') and cleaned['new_password1'] != cleaned['new_password2']:
            self.add_error('new_password2', 'Пароли не совпадают')
        return cleaned


class AvatarUploadForm(forms.Form):
    avatar = forms.ImageField()

    MAX_SIZE = 2 * 1024 * 1024  # 2MB
    ALLOWED_CONTENT_TYPES = {'image/jpeg', 'image/png', 'image/webp'}

    def clean_avatar(self):
        f = self.cleaned_data['avatar']
        ct = getattr(f, 'content_type', '')
        if ct not in self.ALLOWED_CONTENT_TYPES:
            raise ValidationError('Разрешены только изображения JPG/PNG/WEBP')
        if f.size > self.MAX_SIZE:
            raise ValidationError('Максимальный размер файла — 2MB')
        return f
