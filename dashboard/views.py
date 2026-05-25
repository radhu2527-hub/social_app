from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta
from posts.models import Post, Like, Comment, Group
from messaging.models import Message
from stories.models import Story
from users.models import Follow


def is_staff(user):
    return user.is_staff or user.is_superuser

staff_required = user_passes_test(is_staff, login_url='/users/login/')


def get_stats():
    now, week_ago = timezone.now(), timezone.now() - timedelta(days=7)
    return {
        'total_users':    User.objects.count(),
        'new_users_week': User.objects.filter(date_joined__gte=week_ago).count(),
        'total_posts':    Post.objects.count(),
        'posts_week':     Post.objects.filter(created_at__gte=week_ago).count(),
        'total_groups':   Group.objects.count(),
        'total_messages': Message.objects.count(),
        'active_stories': Story.objects.filter(expires_at__gt=now).count(),
        'total_likes':    Like.objects.count(),
        'total_comments': Comment.objects.count(),
        'total_follows':  Follow.objects.count(),
    }


@login_required
@staff_required
def dashboard_home(request):
    now = timezone.now()
    days   = [now - timedelta(days=i) for i in range(6, -1, -1)]
    labels = [d.strftime('%a') for d in days]
    post_counts = [Post.objects.filter(created_at__date=d.date()).count() for d in days]
    user_counts = [User.objects.filter(date_joined__date=d.date()).count() for d in days]
    return render(request, 'dashboard/home.html', {
        'stats':        get_stats(),
        'recent_users': User.objects.order_by('-date_joined')[:6],
        'recent_posts': Post.objects.select_related('author').order_by('-created_at')[:6],
        'labels':       labels,
        'post_counts':  post_counts,
        'user_counts':  user_counts,
    })


@login_required
@staff_required
def user_list(request):
    q     = request.GET.get('q', '')
    users = User.objects.annotate(post_count=Count('posts')).order_by('-date_joined')
    if q:
        users = users.filter(Q(username__icontains=q) | Q(email__icontains=q))
    return render(request, 'dashboard/user_list.html', {'users': users, 'q': q})


@login_required
@staff_required
def toggle_user_active(request, pk):
    u = get_object_or_404(User, pk=pk)
    if u == request.user:
        messages.error(request, "Cannot deactivate your own account.")
        return redirect('dashboard:user_list')
    u.is_active = not u.is_active
    u.save()
    messages.success(request, f"User '{u.username}' {'activated' if u.is_active else 'deactivated'}.")
    return redirect('dashboard:user_list')


@login_required
@staff_required
def toggle_user_staff(request, pk):
    u = get_object_or_404(User, pk=pk)
    if u == request.user:
        messages.error(request, "Cannot change your own staff status.")
        return redirect('dashboard:user_list')
    u.is_staff = not u.is_staff
    u.save()
    messages.success(request, f"Staff {'granted' if u.is_staff else 'revoked'} for '{u.username}'.")
    return redirect('dashboard:user_list')


@login_required
@staff_required
def delete_user(request, pk):
    u = get_object_or_404(User, pk=pk)
    if u == request.user:
        messages.error(request, "Cannot delete your own account.")
        return redirect('dashboard:user_list')
    if request.method == 'POST':
        name = u.username
        u.delete()
        messages.success(request, f"User '{name}' deleted.")
        return redirect('dashboard:user_list')
    return render(request, 'dashboard/confirm_delete.html', {'obj': u, 'label': f'user @{u.username}'})


@login_required
@staff_required
def post_list(request):
    q     = request.GET.get('q', '')
    posts = Post.objects.select_related('author').annotate(
        like_count=Count('likes'), comment_count=Count('comments')
    ).order_by('-created_at')
    if q:
        posts = posts.filter(Q(content__icontains=q) | Q(author__username__icontains=q))
    return render(request, 'dashboard/post_list.html', {'posts': posts, 'q': q})


@login_required
@staff_required
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == 'POST':
        post.delete()
        messages.success(request, 'Post deleted.')
        return redirect('dashboard:post_list')
    return render(request, 'dashboard/confirm_delete.html', {'obj': post, 'label': f'post #{post.pk}'})


@login_required
@staff_required
def group_list(request):
    groups = Group.objects.annotate(
        member_count=Count('members'), post_count=Count('posts')
    ).order_by('-created_at')
    return render(request, 'dashboard/group_list.html', {'groups': groups})


@login_required
@staff_required
def delete_group(request, pk):
    group = get_object_or_404(Group, pk=pk)
    if request.method == 'POST':
        group.delete()
        messages.success(request, 'Group deleted.')
        return redirect('dashboard:group_list')
    return render(request, 'dashboard/confirm_delete.html', {'obj': group, 'label': f'group "{group.name}"'})


@login_required
@staff_required
def story_list(request):
    now     = timezone.now()
    stories = Story.objects.select_related('author').annotate(view_count=Count('views')).order_by('-created_at')
    return render(request, 'dashboard/story_list.html', {'stories': stories, 'now': now})


@login_required
@staff_required
def delete_story(request, pk):
    story = get_object_or_404(Story, pk=pk)
    if request.method == 'POST':
        story.delete()
        messages.success(request, 'Story deleted.')
        return redirect('dashboard:story_list')
    return render(request, 'dashboard/confirm_delete.html', {'obj': story, 'label': f"story by @{story.author.username}"})
