from django.urls import path
from . import views

app_name = "coach"
urlpatterns = [
    path("", views.home, name="home"),
    path("practice/", views.practice, name="practice"),
    path("api/feedback/", views.feedback, name="feedback"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("resume/", views.resume, name="resume"),
    path("about/", views.about, name="about"),
]
