
from django.urls import path
from . import views

app_name = 'scoring'

urlpatterns = [
    path('event/<int:event_id>/ranking/', views.event_ranking, name='event_ranking'),
]
