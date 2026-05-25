from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Post, Like, Comment, Group, GroupMembership
from .forms import PostForm, CommentForm, GroupForm

FEELING_DATA = [
    ('😊','happy'),('😢','sad'),('😍','loved'),('🎉','celebrating'),
    ('😎','cool'),('😴','tired'),('🤔','thoughtful'),('😤','frustrated'),
    ('🙏','grateful'),('💪','motivated'),('😂','amused'),('😮','surprised'),
]
ACTIVITY_DATA = [
    ('✈️','travelling'),('🍽️','eating'),('📚','studying'),('🎮','gaming'),
    ('🎵','listening to music'),('🏋️','working out'),('👨‍💻','coding'),
    ('🎬','watching a movie'),('☕','having coffee'),("🌙","can't sleep"),
]


@login_required
def create_post(request):
    if request.method == 'POST':
        content        = request.POST.get('content', '').strip()
        image          = request.FILES.get('image')
        feeling_emoji  = request.POST.get('feeling_emoji', '')
        feeling_label  = request.POST.get('feeling_label', '')
        activity_emoji = request.POST.get('activity_emoji', '')
        activity_label = request.POST.get('activity_label', '')

        suffix = ''
        if feeling_emoji and feeling_label:
            suffix += f' — feeling {feeling_emoji} {feeling_label}'
        if activity_emoji and activity_label:
            suffix += f' — {activity_emoji} {activity_label}'

        full_content = content + suffix
        if not full_content.strip() and not image:
            messages.error(request, 'Please add text or a photo.')
            return redirect('core:feed')

        post = Post(author=request.user, content=full_content)
        if image:
            post.image = image
        post.save()
        messages.success(request, 'Post created!')
        return redirect('core:feed')

    return render(request, 'posts/create_post.html', {
        'feeling_data':  FEELING_DATA,
        'activity_data': ACTIVITY_DATA,
    })


@login_required
def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            Comment.objects.create(author=request.user, post=post, content=content)
        return redirect('posts:post_detail', pk=pk)
    is_liked = Like.objects.filter(user=request.user, post=post).exists()
    return render(request, 'posts/post_detail.html', {
        'post':     post,
        'is_liked': is_liked,
        'comment_form': CommentForm(),
    })


@login_required
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    if request.method == 'POST':
        post.delete()
        messages.success(request, 'Post deleted.')
    return redirect('core:feed')


@login_required
def like_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    like, created = Like.objects.get_or_create(user=request.user, post=post)
    if not created:
        like.delete()
        liked = False
    else:
        liked = True
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'liked': liked, 'count': post.get_likes_count()})
    return redirect(request.META.get('HTTP_REFERER', '/'))


@login_required
def share_post(request, pk):
    original = get_object_or_404(Post, pk=pk)
    if request.method == 'POST':
        share_text = request.POST.get('share_text', '').strip()
        content = f'{share_text}\n\n📢 Shared from @{original.author.username}:\n"{original.content[:200]}"'
        p = Post(author=request.user, content=content)
        if original.image:
            p.image = original.image
        p.save()
        messages.success(request, 'Post shared to your feed!')
        return redirect('core:feed')
    return render(request, 'posts/share_post.html', {'original': original})


@login_required
def group_list(request):
    return render(request, 'posts/group_list.html', {
        'groups':    Group.objects.all().order_by('-created_at'),
        'my_groups': request.user.joined_groups.all(),
    })


@login_required
def group_detail(request, pk):
    group     = get_object_or_404(Group, pk=pk)
    is_member = GroupMembership.objects.filter(user=request.user, group=group).exists()
    if request.method == 'POST' and is_member:
        content = request.POST.get('content', '').strip()
        image   = request.FILES.get('image')
        if content or image:
            p = Post(author=request.user, group=group, content=content)
            if image:
                p.image = image
            p.save()
        return redirect('posts:group_detail', pk=pk)
    return render(request, 'posts/group_detail.html', {
        'group':     group,
        'is_member': is_member,
        'posts':     group.posts.order_by('-created_at'),
    })


@login_required
def create_group(request):
    if request.method == 'POST':
        form = GroupForm(request.POST, request.FILES)
        if form.is_valid():
            group = form.save(commit=False)
            group.created_by = request.user
            group.save()
            GroupMembership.objects.create(user=request.user, group=group, role='admin')
            messages.success(request, f'Group "{group.name}" created!')
            return redirect('posts:group_detail', pk=group.pk)
    else:
        form = GroupForm()
    return render(request, 'posts/create_group.html', {'form': form})


@login_required
def join_group(request, pk):
    group = get_object_or_404(Group, pk=pk)
    mem, created = GroupMembership.objects.get_or_create(user=request.user, group=group)
    if not created:
        mem.delete()
        messages.info(request, f'You left "{group.name}".')
    else:
        messages.success(request, f'You joined "{group.name}"!')
    return redirect('posts:group_detail', pk=pk)
