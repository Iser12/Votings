from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

import main.views as main_views
from votes import views as vote_views
from django.conf import settings
from django.conf.urls.static import static

import main.views
from main import auth_views
from votes import views as votes_views


urlpatterns = [
    path('admin/', admin.site.urls),

    # auth
    path('login/', auth_views.LoginView.as_view(template_name='auth/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('register/', main_views.register_view, name='register'),

    # pages
    path('profile/', main_views.profile_view, name='profile'),
    path('results/', main_views.results_link, name='results'),

    # api
    path('api/auth/register/', auth_views.api_register, name='api_register'),
    path('api/auth/login/', auth_views.api_login, name='api_login'),
    path('api/auth/logout/', auth_views.api_logout, name='api_logout'),
    path('api/profile/', auth_views.api_profile, name='api_profile'),
    path('api/profile/avatar/', auth_views.api_avatar_upload, name='api_avatar_upload'),
    path('api/auth/password-reset/request/', auth_views.api_password_reset_request, name='api_password_reset_request'),
    path('api/auth/password-reset/confirm/', auth_views.api_password_reset_confirm, name='api_password_reset_confirm'),

    # existing
    path('votes/', include('votes.urls')),
    path('voting/<int:voting_id>/', vote_views.voting_detail, name='voting_detail'),
    path('', vote_views.home, name='home'),
    path('edit_poll/', main_views.edit_poll, name='edit_poll'),
    path('search/', main_views.search_votings, name='search_votings'),

    #path('', views.available_votings, name='available_votings'),
    #path('voting/<int:voting_id>/', views.voting_detail, name='voting_detail'),
    #path('favorites/<int:voting_id>/', views.favorites, name='favorites'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
