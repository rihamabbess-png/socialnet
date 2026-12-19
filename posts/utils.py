from django.db.models import Count, Exists, OuterRef

from .models import Like


def annotate_posts(queryset, user):
    """Add like counts, a 'liked by me' flag, and comments to a post list."""
    liked = Like.objects.filter(post=OuterRef("pk"), user=user)
    return (
        queryset.select_related("author")
        .annotate(
            like_total=Count("likes", distinct=True),
            liked_by_me=Exists(liked),
        )
        .prefetch_related("comments__author")
    )