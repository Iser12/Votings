
from django.urls import path
from . import views

app_name = 'votes'

urlpatterns = [
    path('', views.home, name='home'),
    path('create/', views.create_voting, name='create_voting'),
    path('<int:voting_id>/edit/', views.edit_voting, name='edit_voting'),  # РЕДАКТИРОВАНИЕ
    path('<int:voting_id>/', views.voting_detail, name='voting_detail'),
    path('<int:voting_id>/vote/', views.vote, name='vote'),
]