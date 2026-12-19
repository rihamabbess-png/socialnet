from django.conf import settings
from django.db import models


class Notification(models.Model):
    class Kind(models.TextChoices):
        FRIEND_REQUEST = "FRIEND_REQUEST", "Friend request"
        FRIEND_ACCEPTED = "FRIEND_ACCEPTED", "Friend accepted"
        NEW_POST = "NEW_POST", "New post"
        LIKE = "LIKE", "Like"
        COMMENT = "COMMENT", "Comment"

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="triggered_notifications",
    )
    kind = models.CharField(max_length=20, choices=Kind.choices)
    post = models.ForeignKey(
        "posts.Post",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="notifications",
    )
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.actor} to {self.recipient}: {self.get_kind_display()}"