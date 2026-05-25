from django.db import models
from django.contrib.auth.models import User


class Group(models.Model):
    name        = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    cover_image = models.ImageField(upload_to='groups/', blank=True, null=True)
    created_by  = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_groups')
    members     = models.ManyToManyField(User, through='GroupMembership', related_name='joined_groups')
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def get_members_count(self):
        return self.members.count()


class GroupMembership(models.Model):
    ROLE_CHOICES = [('member', 'Member'), ('admin', 'Admin')]
    user      = models.ForeignKey(User, on_delete=models.CASCADE)
    group     = models.ForeignKey(Group, on_delete=models.CASCADE)
    role      = models.CharField(max_length=10, choices=ROLE_CHOICES, default='member')
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'group')


class Post(models.Model):
    author     = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    content    = models.TextField(max_length=2000, blank=True)
    image      = models.ImageField(upload_to='posts/', blank=True, null=True)
    group      = models.ForeignKey(Group, on_delete=models.SET_NULL, null=True, blank=True, related_name='posts')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.author.username}: {self.content[:50]}'

    def get_likes_count(self):
        return self.likes.count()

    def is_liked_by(self, user):
        return self.likes.filter(user=user).exists()


class Like(models.Model):
    user       = models.ForeignKey(User, on_delete=models.CASCADE, related_name='likes')
    post       = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'post')


class Comment(models.Model):
    author     = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    post       = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    content    = models.TextField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']
