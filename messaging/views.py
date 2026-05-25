from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Conversation, Message


@login_required
def inbox(request):
    conversations = request.user.conversations.prefetch_related('participants', 'messages').order_by('-created_at')
    conv_list = []
    for convo in conversations:
        other = convo.participants.exclude(id=request.user.id).first()
        last  = convo.messages.order_by('-created_at').first()
        conv_list.append({'convo': convo, 'other': other, 'last': last})
    return render(request, 'messaging/inbox.html', {'conv_list': conv_list})


@login_required
def conversation_detail(request, pk):
    conversation = get_object_or_404(Conversation, pk=pk)
    if request.user not in conversation.participants.all():
        return redirect('messaging:inbox')

    conversation.messages.exclude(sender=request.user).update(is_read=True)

    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            Message.objects.create(conversation=conversation, sender=request.user, content=content)
        return redirect('messaging:conversation', pk=pk)

    other_user   = conversation.participants.exclude(id=request.user.id).first()
    messages_qs  = conversation.messages.all()

    # sidebar list
    conv_list = []
    for convo in request.user.conversations.prefetch_related('participants','messages').order_by('-created_at'):
        other = convo.participants.exclude(id=request.user.id).first()
        last  = convo.messages.order_by('-created_at').first()
        conv_list.append({'convo': convo, 'other': other, 'last': last})

    return render(request, 'messaging/conversation.html', {
        'conversation': conversation,
        'messages_qs':  messages_qs,
        'other_user':   other_user,
        'conv_list':    conv_list,
    })


@login_required
def start_conversation(request, username):
    other = get_object_or_404(User, username=username)
    if other == request.user:
        return redirect('messaging:inbox')
    conversation = None
    for convo in request.user.conversations.all():
        if convo.participants.filter(id=other.id).exists():
            conversation = convo
            break
    if not conversation:
        conversation = Conversation.objects.create()
        conversation.participants.add(request.user, other)
    return redirect('messaging:conversation', pk=conversation.pk)
