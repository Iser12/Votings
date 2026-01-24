from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

import main.views
from main import auth_views
from votes import views as votes_views


urlpatterns = [
    path('admin/', admin.site.urls),

    # Главная (голосования) — namespace votes
    path('', include(('votes.urls', 'votes'), namespace='votes')),

    # Профиль (страница)
    path('profile/', auth_views.profile_page, name='profile'),

    # Auth pages
    path('auth/login/', auth_views.login_page, name='login_page'),
    path('auth/register/', auth_views.register_page, name='register_page'),
    path('auth/password-reset/', auth_views.password_reset_page, name='password_reset_page'),
    path('auth/password-reset/confirm/', auth_views.password_reset_confirm_page, name='password_reset_confirm_page'),

    # API
    path('api/auth/register/', auth_views.api_register, name='api_register'),
    path('api/auth/login/', auth_views.api_login, name='api_login'),
    path('api/auth/logout/', auth_views.api_logout, name='api_logout'),
    path('api/profile/', auth_views.api_profile, name='api_profile'),
    path('api/profile/avatar/', auth_views.api_avatar_upload, name='api_avatar_upload'),
    path('api/auth/password-reset/request/', auth_views.api_password_reset_request, name='api_password_reset_request'),
    path('api/auth/password-reset/confirm/', auth_views.api_password_reset_confirm, name='api_password_reset_confirm'),

    # Старые страницы (если реально используются)
    path('results/', main.views.results_link),
    path('edit_poll/', main.views.edit_poll, name='edit_poll'),
    path('voting/<int:voting_id>/', votes_views.voting_detail, name='voting_detail'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
