from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from friends.utils import friend_ids
from .forms import PostForm
from .models import Comment, Like, Post
from .utils import annotate_posts


def _can_see(user, post):
    return post.author_id == user.id or post.author_id in friend_ids(user)


def _redirect_back(request, fallback="feed"):
    next_url = request.POST.get("next", "")
    if url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect(fallback)


@login_required
def feed(request):
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, "Your post has been published.")
            return redirect("feed")
    else:
        form = PostForm()

    # Show your own posts and your friends' posts only.
    visible_authors = friend_ids(request.user) | {request.user.id}
    posts = annotate_posts(Post.objects.filter(author_id__in=visible_authors), request.user)
    return render(request, "posts/feed.html", {"form": form, "posts": posts})


@login_required
@require_POST
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    post.delete()
    messages.info(request, "Post deleted.")
    return redirect("feed")


@login_required
@require_POST
def toggle_like(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if not _can_see(request.user, post):
        raise Http404
    like, created = Like.objects.get_or_create(post=post, user=request.user)
    if not created:
        like.delete()  # pressing again removes the like
    return _redirect_back(request)


@login_required
@require_POST
def add_comment(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if not _can_see(request.user, post):
        raise Http404
    text = request.POST.get("text", "").strip()
    if not text:
        messages.error(request, "A comment can't be empty.")
    elif len(text) > 500:
        messages.error(request, "Comments can be 500 characters at most.")
    else:
        Comment.objects.create(post=post, author=request.user, text=text)
    return _redirect_back(request)


@login_required
@require_POST
def delete_comment(request, pk):
    comment = get_object_or_404(Comment.objects.select_related("post"), pk=pk)
    # The comment's author and the post's author can both delete it.
    if request.user not in (comment.author, comment.post.author):
        raise Http404
    comment.delete()
    return _redirect_back(request)