from django.utils import timezone

from .models import Conversation, ConversationRead, Message


def unread_for(conversation, user):
    read = ConversationRead.objects.filter(conversation=conversation, user=user).first()
    qs = Message.objects.filter(conversation=conversation).exclude(sender=user)
    if read:
        qs = qs.filter(created_at__gt=read.last_read_at)
    return qs.count()


def mark_read(conversation, user):
    ConversationRead.objects.update_or_create(
        conversation=conversation,
        user=user,
        defaults={"last_read_at": timezone.now()},
    )


def total_unread(user):
    return sum(unread_for(conv, user) for conv in Conversation.objects.filter(participants=user))