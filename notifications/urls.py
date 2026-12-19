from django.urls import path

from . import views

urlpatterns = [
    path("", views.notifications_page, name="notifications"),
    path("read/", views.mark_all_read, name="notifications_read"),
    path("<int:pk>/open/", views.open_notification, name="notification_open"),
]