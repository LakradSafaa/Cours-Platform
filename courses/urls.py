from django.urls import path
from . import views

urlpatterns = [
    path(
        "",
        views.home,
        name="home"
    ),

    path(
        "course/<str:folder_id>/",
        views.course_detail,
        name="course_detail"
    ),

    path(
        "chatbot/",
        views.chatbot_api,
        name="chatbot_api"
    ),
]