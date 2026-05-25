from django import forms
from .models import Post, Comment, Group


class PostForm(forms.ModelForm):
    class Meta:
        model   = Post
        fields  = ['content', 'image']
        widgets = {'content': forms.Textarea(attrs={'rows': 3, 'placeholder': "What's on your mind?"})}


class CommentForm(forms.ModelForm):
    class Meta:
        model   = Comment
        fields  = ['content']
        widgets = {'content': forms.TextInput(attrs={'placeholder': 'Write a comment...'})}


class GroupForm(forms.ModelForm):
    class Meta:
        model   = Group
        fields  = ['name', 'description', 'cover_image']
        widgets = {'description': forms.Textarea(attrs={'rows': 3})}
