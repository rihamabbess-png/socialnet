from chat.utils import total_unread
from friends.models import FriendRequest

from .models import Notification


def unread_counts(request):
    if not request.user.is_authenticated:
        return {}
    return {
        "unread_notifications": Notification.objects.filter(
            recipient=request.user, is_read=False
        ).count(),
        "pending_friend_requests": FriendRequest.objects.filter(
            to_user=request.user, status="PENDING"
        ).count(),
        "unread_messages": total_unread(request.user),
    }