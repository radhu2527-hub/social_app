from django.urls import path
from . import views

app_name = 'stories'

urlpatterns = [
    path('create/',          views.create_story, name='create'),
    path('<int:pk>/',        views.view_story,   name='view'),
    path('<int:pk>/delete/', views.delete_story, name='delete'),
]
