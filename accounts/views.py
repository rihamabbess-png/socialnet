from posts.utils import annotate_posts
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from friends.models import FriendRequest
from friends.utils import are_friends
from posts.models import Post
from .forms import ProfileForm, SignUpForm
from .models import User


def signup(request):
    if request.user.is_authenticated:
        return redirect("feed")
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("feed")
    else:
        form = SignUpForm()
    return render(request, "accounts/signup.html", {"form": form})


@login_required
def profile(request, username):
    owner = get_object_or_404(User, username=username)
    is_me = owner == request.user
    is_friend = are_friends(request.user, owner)
    can_view = is_me or owner.is_public_profile or is_friend
    posts = annotate_posts(Post.objects.filter(author=owner), request.user) if can_view else Post.objects.none()
    pending_sent = FriendRequest.objects.filter(
        from_user=request.user, to_user=owner, status=FriendRequest.Status.PENDING
    ).exists()
    return render(request, "accounts/profile.html", {
        "owner": owner,
        "is_friend": is_friend,
        "can_view": can_view,
        "posts": posts,
        "pending_sent": pending_sent,
    })


@login_required
def profile_edit(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated.")
            return redirect("profile", username=request.user.username)
    else:
        form = ProfileForm(instance=request.user)
    return render(request, "accounts/profile_edit.html", {"form": form})