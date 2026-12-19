from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver

from friends.models import FriendRequest
from friends.utils import friend_ids
from posts.models import Comment, Like, Post

from .models import Notification

User = get_user_model()


def _notify(recipient, actor, kind, post=None):
    # Never notify someone about their own action.
    if recipient == actor:
        return
    Notification.objects.create(
        recipient=recipient,
        actor=actor,
        kind=kind,
        post=post,
    )


@receiver(post_save, sender=FriendRequest)
def friend_request_saved(sender, instance, created, **kwargs):
    if created and instance.status == "PENDING":
        _notify(instance.to_user, instance.from_user, Notification.Kind.FRIEND_REQUEST)
    elif instance.status == "ACCEPTED":
        _notify(instance.from_user, instance.to_user, Notification.Kind.FRIEND_ACCEPTED)


@receiver(post_save, sender=Like)
def like_saved(sender, instance, created, **kwargs):
    if created:
        _notify(instance.post.author, instance.user, Notification.Kind.LIKE, post=instance.post)


@receiver(post_save, sender=Comment)
def comment_saved(sender, instance, created, **kwargs):
    if created:
        _notify(instance.post.author, instance.author, Notification.Kind.COMMENT, post=instance.post)


@receiver(post_save, sender=Post)
def post_saved(sender, instance, created, **kwargs):
    if not created:
        return
    # Tell every friend of the author about the new post.
    friends = User.objects.filter(id__in=friend_ids(instance.author))
    Notification.objects.bulk_create(
        [
            Notification(
                recipient=friend,
                actor=instance.author,
                kind=Notification.Kind.NEW_POST,
                post=instance,
            )
            for friend in friends
        ]
    )