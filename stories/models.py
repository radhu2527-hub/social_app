from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta


def story_expires_at():
    return timezone.now() + timedelta(hours=24)


class Story(models.Model):
    author     = models.ForeignKey(User, on_delete=models.CASCADE, related_name='stories')
    image      = models.ImageField(upload_to='stories/', blank=True, null=True)
    text       = models.CharField(max_length=200, blank=True)
    bg_color   = models.CharField(max_length=7, default='#1877F2')
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(default=story_expires_at)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.author.username}'s story"

    def is_expired(self):
        return timezone.now() > self.expires_at

    def time_left(self):
        delta = self.expires_at - timezone.now()
        if delta.total_seconds() <= 0:
            return 'Expired'
        h = int(delta.total_seconds() // 3600)
        m = int((delta.total_seconds() % 3600) // 60)
        return f'{h}h {m}m left' if h else f'{m}m left'


class StoryView(models.Model):
    story     = models.ForeignKey(Story, on_delete=models.CASCADE, related_name='views')
    viewer    = models.ForeignKey(User, on_delete=models.CASCADE)
    viewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('story', 'viewer')
