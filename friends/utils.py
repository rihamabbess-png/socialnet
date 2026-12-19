from django.db.models import Q

from .models import FriendRequest


def are_friends(user_a, user_b):
    return FriendRequest.objects.filter(
        status=FriendRequest.Status.ACCEPTED,
    ).filter(
        Q(from_user=user_a, to_user=user_b) | Q(from_user=user_b, to_user=user_a)
    ).exists()


def friend_ids(user):
    pairs = FriendRequest.objects.filter(
        status=FriendRequest.Status.ACCEPTED,
    ).filter(
        Q(from_user=user) | Q(to_user=user)
    ).values_list("from_user_id", "to_user_id")

    ids = set()
    for from_id, to_id in pairs:
        ids.add(to_id if from_id == user.id else from_id)
    return ids