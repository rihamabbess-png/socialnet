from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Notification


@login_required
def notifications_page(request):
    notes = Notification.objects.filter(recipient=request.user).select_related("actor", "post")[:100]
    return render(request, "notifications/notifications.html", {"notes": notes})


@login_required
def open_notification(request, pk):
    note = get_object_or_404(Notification, pk=pk, recipient=request.user)
    note.is_read = True
    note.save(update_fields=["is_read"])
    if note.kind in (Notification.Kind.FRIEND_REQUEST, Notification.Kind.FRIEND_ACCEPTED):
        return redirect("friends")
    return redirect("feed")


@login_required
@require_POST
def mark_all_read(request):
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    return redirect("notifications")