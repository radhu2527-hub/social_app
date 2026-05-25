from django.contrib import admin
from .models import Post, Like, Comment, Group, GroupMembership

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display  = ['author', 'content', 'group', 'created_at']
    search_fields = ['author__username', 'content']

@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display  = ['name', 'created_by', 'created_at']
    search_fields = ['name']

admin.site.register(Like)
admin.site.register(Comment)
admin.site.register(GroupMembership)
