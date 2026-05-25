from django.urls import path
from . import views

app_name = 'posts'

urlpatterns = [
    path('create/',               views.create_post,  name='create_post'),
    path('<int:pk>/',             views.post_detail,  name='post_detail'),
    path('<int:pk>/delete/',      views.delete_post,  name='delete_post'),
    path('<int:pk>/like/',        views.like_post,    name='like_post'),
    path('<int:pk>/share/',       views.share_post,   name='share_post'),
    path('groups/',               views.group_list,   name='group_list'),
    path('groups/create/',        views.create_group, name='create_group'),
    path('groups/<int:pk>/',      views.group_detail, name='group_detail'),
    path('groups/<int:pk>/join/', views.join_group,   name='join_group'),
]
