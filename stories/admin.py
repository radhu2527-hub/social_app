from django.contrib import admin
from .models import Story, StoryView

@admin.register(Story)
class StoryAdmin(admin.ModelAdmin):
    list_display = ['author', 'created_at', 'expires_at']
    search_fields = ['author__username']

admin.site.register(StoryView)
