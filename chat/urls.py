from django.urls import path
from . import views

app_name = "chat"

urlpatterns = [
    # صفحة الدردشة لاستشارة معيّنة
    path(
        "consultation/<int:consultation_id>/",
        views.chat_room,
        name="chat_room",
    ),
]
