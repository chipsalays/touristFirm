from django.urls import path
from . import views

app_name = "blog"

urlpatterns = [
    path("", views.blog_list, name="blog_list"),
    path("create/", views.blog_create, name="blog_create"),
    path("<slug:slug>/", views.blog_detail, name="blog_detail"),
    path("<int:pk>/edit/", views.blog_edit, name="blog_edit"),
    path("<int:pk>/delete/", views.blog_delete, name="blog_delete"),
]
