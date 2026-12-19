from django import forms

from .models import Post


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["text", "image"]
        widgets = {
            "text": forms.Textarea(attrs={"rows": 3, "placeholder": "What's on your mind?"}),
        }

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get("text") and not cleaned.get("image"):
            raise forms.ValidationError("Write something or add an image.")
        return cleaned

    def clean_image(self):
        image = self.cleaned_data.get("image")
        if image and image.size > 5 * 1024 * 1024:
            raise forms.ValidationError("The image must be 5 MB or smaller.")
        return image