from django.utils.http import url_has_allowed_host_and_scheme
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import User
from .models import FriendRequest
from .utils import friend_ids

PENDING = FriendRequest.Status.PENDING
ACCEPTED = FriendRequest.Status.ACCEPTED
DECLINED = FriendRequest.Status.DECLINED


@login_required
def friends_page(request):
    user = request.user
    return render(request, "friends/friends.html", {
        "friends": User.objects.filter(id__in=friend_ids(user)).order_by("username"),
        "incoming": FriendRequest.objects.filter(to_user=user, status=PENDING).select_related("from_user"),
        "outgoing": FriendRequest.objects.filter(from_user=user, status=PENDING).select_related("to_user"),
    })


@login_required
@require_POST
def send_request(request, user_id):
    target = get_object_or_404(User, pk=user_id)
    if target == request.user:
        messages.error(request, "You can't add yourself.")
        return redirect("profile", username=target.username)

    existing = FriendRequest.objects.filter(
        Q(from_user=request.user, to_user=target) | Q(from_user=target, to_user=request.user)
    ).first()

    if existing is None:
        FriendRequest.objects.create(from_user=request.user, to_user=target)
        messages.success(request, f"Friend request sent to {target.username}.")
    elif existing.status == ACCEPTED:
        messages.info(request, "You are already friends.")
    elif existing.status == PENDING:
        messages.info(request, "A friend request is already pending between you two.")
    else:  # it was declined earlier, so send it again
        existing.from_user = request.user
        existing.to_user = target
        existing.status = PENDING
        existing.save()
        messages.success(request, f"Friend request sent to {target.username}.")

    next_url = request.POST.get("next", "")
    if url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect("profile", username=target.username)

@login_required
@require_POST
def accept_request(request, pk):
    fr = get_object_or_404(FriendRequest, pk=pk, to_user=request.user, status=PENDING)
    fr.status = ACCEPTED
    fr.save()
    messages.success(request, f"You and {fr.from_user.username} are now friends.")
    return redirect("friends")


@login_required
@require_POST
def decline_request(request, pk):
    fr = get_object_or_404(FriendRequest, pk=pk, to_user=request.user, status=PENDING)
    fr.status = DECLINED
    fr.save()
    return redirect("friends")


@login_required
@require_POST
def cancel_request(request, pk):
    fr = get_object_or_404(FriendRequest, pk=pk, from_user=request.user, status=PENDING)
    fr.delete()
    messages.info(request, "Friend request cancelled.")
    return redirect("friends")


@login_required
@require_POST
def unfriend(request, user_id):
    other = get_object_or_404(User, pk=user_id)
    FriendRequest.objects.filter(status=ACCEPTED).filter(
        Q(from_user=request.user, to_user=other) | Q(from_user=other, to_user=request.user)
    ).delete()
    messages.info(request, f"You are no longer friends with {other.username}.")
    return redirect("friends")


@login_required
def search_people(request):
    query = request.GET.get("q", "").strip()
    results = []
    if query:
        results = (
            User.objects.filter(
                Q(username__icontains=query)
                | Q(first_name__icontains=query)
                | Q(last_name__icontains=query)
            )
            .exclude(pk=request.user.pk)
            .order_by("username")[:30]
        )

    friends = friend_ids(request.user)
    sent = set(FriendRequest.objects.filter(
        from_user=request.user, status=PENDING).values_list("to_user_id", flat=True))
    received = set(FriendRequest.objects.filter(
        to_user=request.user, status=PENDING).values_list("from_user_id", flat=True))

    rows = []
    for person in results:
        if person.id in friends:
            status = "friends"
        elif person.id in sent:
            status = "sent"
        elif person.id in received:
            status = "received"
        else:
            status = "none"
        rows.append({"user": person, "status": status})

    return render(request, "friends/search.html", {"query": query, "rows": rows})    