from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from posts.models import Post
from users.models import Follow
from stories.models import Story


@login_required
def feed(request):
    following_ids = list(
        Follow.objects.filter(follower=request.user).values_list('following_id', flat=True)
    )
    posts = Post.objects.filter(
        author_id__in=following_ids + [request.user.id],
        group__isnull=True
    ).select_related('author', 'author__profile').prefetch_related('likes', 'comments')

    liked_post_ids = set(request.user.likes.values_list('post_id', flat=True))

    # Group active stories by author
    active_stories = Story.objects.filter(
        expires_at__gt=timezone.now(),
        author_id__in=following_ids + [request.user.id]
    ).select_related('author', 'author__profile').order_by('author_id', '-created_at')

    authors_seen, grouped = [], {}
    for story in active_stories:
        uid = story.author_id
        if uid not in grouped:
            grouped[uid] = {'author': story.author, 'latest': story}
            authors_seen.append(uid)
    story_groups = [grouped[uid] for uid in authors_seen]

    my_stories = Story.objects.filter(author=request.user, expires_at__gt=timezone.now())

    return render(request, 'core/feed.html', {
        'posts':          posts,
        'liked_post_ids': liked_post_ids,
        'story_groups':   story_groups,
        'my_stories':     my_stories,
    })


def home(request):
    if request.user.is_authenticated:
        return feed(request)
    return render(request, 'core/landing.html')
