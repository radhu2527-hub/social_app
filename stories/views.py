from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Story, StoryView
from .forms import StoryForm


@login_required
def create_story(request):
    if request.method == 'POST':
        form = StoryForm(request.POST, request.FILES)
        if form.is_valid():
            story = form.save(commit=False)
            story.author = request.user
            story.save()
            return redirect('core:feed')
    else:
        form = StoryForm()
    return render(request, 'stories/create_story.html', {'form': form})


@login_required
def view_story(request, pk):
    story = get_object_or_404(Story, pk=pk)
    if story.is_expired():
        story.delete()
        return redirect('core:feed')
    StoryView.objects.get_or_create(story=story, viewer=request.user)
    # next story from same author
    next_story = Story.objects.filter(
        author=story.author, expires_at__gt=timezone.now(), id__gt=story.id
    ).first()
    return render(request, 'stories/view_story.html', {
        'story':      story,
        'next_story': next_story,
        'view_count': story.views.count(),
    })


@login_required
def delete_story(request, pk):
    story = get_object_or_404(Story, pk=pk, author=request.user)
    if request.method == 'POST':
        story.delete()
    return redirect('core:feed')
