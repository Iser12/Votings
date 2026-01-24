from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

import main.views as main_views
from votes import views as vote_views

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
    path('api/profile/', main_views.api_profile, name='api_profile'),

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
