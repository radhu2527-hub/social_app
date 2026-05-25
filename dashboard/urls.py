from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('',                           views.dashboard_home,      name='home'),
    path('users/',                     views.user_list,           name='user_list'),
    path('users/<int:pk>/activate/',   views.toggle_user_active,  name='toggle_active'),
    path('users/<int:pk>/staff/',      views.toggle_user_staff,   name='toggle_staff'),
    path('users/<int:pk>/delete/',     views.delete_user,         name='delete_user'),
    path('posts/',                     views.post_list,           name='post_list'),
    path('posts/<int:pk>/delete/',     views.delete_post,         name='delete_post'),
    path('groups/',                    views.group_list,          name='group_list'),
    path('groups/<int:pk>/delete/',    views.delete_group,        name='delete_group'),
    path('stories/',                   views.story_list,          name='story_list'),
    path('stories/<int:pk>/delete/',   views.delete_story,        name='delete_story'),
]
