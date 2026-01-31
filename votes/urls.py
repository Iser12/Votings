from django.urls import path
from . import views

app_name = 'votes'

urlpatterns = [
    path('', views.available_votings, name='available_votings'),
    path('home/', views.available_votings, name='home'),  # Добавляем алиас для home
    path('favorites/<int:voting_id>/', views.toggle_favorite, name='favorites'),
    path('create/', views.create_voting, name='create_voting'),
    path('<int:voting_id>/edit/', views.edit_voting, name='edit_voting'),
    path('<int:voting_id>/detail/', views.voting_detail, name='voting_detail'),
    path('<int:voting_id>/vote/', views.vote, name='vote'),
]