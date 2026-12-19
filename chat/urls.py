from django.urls import path

from . import views

urlpatterns = [
    path("", views.inbox, name="chat_inbox"),
    path("start/<int:user_id>/", views.start_chat, name="start_chat"),
    path("<int:pk>/", views.conversation_detail, name="chat_detail"),
]