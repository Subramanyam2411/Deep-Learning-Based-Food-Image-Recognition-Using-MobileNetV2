from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),           # Home page -> users/index.html
    path("upload/", views.upload_image, name="upload"),   # Image upload handler
]
