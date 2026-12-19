from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from friends.utils import are_friends, friend_ids

from .models import Conversation, Message
from .utils import mark_read, unread_for

User = get_user_model()


def _other(conversation, user):
    return conversation.participants.exclude(pk=user.pk).first()


@login_required
def inbox(request):
    conversations = (
        Conversation.objects.filter(participants=request.user)
        .prefetch_related("participants", "messages")
    )
    rows = []
    for conv in conversations:
        msgs = list(conv.messages.all())
        rows.append({
            "conv": conv,
            "other": _other(conv, request.user),
            "last": msgs[-1] if msgs else None,
            "unread": unread_for(conv, request.user),
        })
    friends = User.objects.filter(id__in=friend_ids(request.user)).order_by("username")
    return render(request, "chat/inbox.html", {"rows": rows, "friends": friends})


@login_required
def start_chat(request, user_id):
    other = get_object_or_404(User, pk=user_id)
    if other == request.user or not are_friends(request.user, other):
        messages.error(request, "You can only chat with your friends.")
        return redirect("friends")

    conv = (
        Conversation.objects.filter(participants=request.user)
        .filter(participants=other)
        .first()
    )
    if conv is None:
        conv = Conversation.objects.create()
        conv.participants.add(request.user, other)
    return redirect("chat_detail", pk=conv.pk)


@login_required
def conversation_detail(request, pk):
    conv = get_object_or_404(Conversation, pk=pk, participants=request.user)

    if request.method == "POST":
        text = request.POST.get("text", "").strip()
        if text:
            Message.objects.create(conversation=conv, sender=request.user, text=text[:2000])
        return redirect("chat_detail", pk=conv.pk)

    mark_read(conv, request.user)
    return render(request, "chat/conversation.html", {
        "conv": conv,
        "other": _other(conv, request.user),
        "chat_messages": conv.messages.select_related("sender"),
    })