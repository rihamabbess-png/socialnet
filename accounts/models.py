from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    bio = models.TextField(blank=True, max_length=500)
    profile_photo = models.ImageField(upload_to="profile_photos/", blank=True, null=True)
    is_public_profile = models.BooleanField(
        default=True,
        help_text="If unchecked, only friends can see this profile.",
    )

    def __str__(self):
        return self.username