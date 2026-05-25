from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from users.models import Profile, Follow
from users.forms import RegisterForm, ProfileUpdateForm, UserUpdateForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect('core:feed')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to SocialBook, {user.username}!')
            return redirect('core:feed')
    else:
        form = RegisterForm()
    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('core:feed')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect(request.GET.get('next', '/'))
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'users/login.html')


@login_required
def logout_view(request):
    logout(request)
    return redirect('users:login')


@login_required
def profile_view(request, username):
    profile_user   = get_object_or_404(User, username=username)
    posts          = profile_user.posts.order_by('-created_at')
    is_following   = Follow.objects.filter(follower=request.user, following=profile_user).exists()
    return render(request, 'users/profile.html', {
        'profile_user':    profile_user,
        'profile':         profile_user.profile,
        'posts':           posts,
        'is_following':    is_following,
        'followers_count': profile_user.followers.count(),
        'following_count': profile_user.following.count(),
    })


@login_required
def edit_profile_view(request, username):
    if request.user.username != username:
        return redirect('users:profile', username=request.user.username)

    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('users:profile', username=request.user.username)
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.profile)

    return render(request, 'users/edit_profile.html', {
        'u_form': u_form,
        'p_form': p_form,
    })


@login_required
def follow_toggle(request, username):
    target = get_object_or_404(User, username=username)
    if target == request.user:
        return redirect('users:profile', username=username)
    follow, created = Follow.objects.get_or_create(follower=request.user, following=target)
    if not created:
        follow.delete()
        messages.info(request, f'Unfollowed {target.username}.')
    else:
        messages.success(request, f'Now following {target.username}!')
    return redirect('users:profile', username=username)


@login_required
def search_users(request):
    query = request.GET.get('q', '')
    users = []
    if query:
        users = User.objects.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        ).exclude(id=request.user.id)
    return render(request, 'users/search.html', {'users': users, 'query': query})
