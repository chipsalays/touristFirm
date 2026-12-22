from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from core.decorators import role_required
from .models import Post
from .forms import PostForm


def blog_list(request):
    posts = Post.objects.filter(status="published").select_related("author")
    search = request.GET.get("search")
    country = request.GET.get("country")
    if search:
        posts = posts.filter(title__icontains=search)
    if country:
        posts = posts.filter(country=country)

    country_flags = {
        "kenia": "🇰🇪",
        "танзания": "🇹🇿",
        "юар": "🇿🇦",
        "египет": "🇪🇬",
        "марокко": "🇲🇦",
        "эфиопия": "🇪🇹",
        "гана": "🇬🇭",
        "ботсвана": "🇧🇼",
        "мадагаскар": "🇲🇬",
        "зумбия": "🇿🇲",
    }

    return render(request, "blog/blog_list.html", {
        "posts": posts,
        "selected_country": country,
        "post_country_choices": Post.COUNTRY_CHOICES,
        "post_country_flags": country_flags,
    })


def blog_detail(request, slug):
    post = get_object_or_404(Post, slug=slug, status="published")
    return render(request, "blog/blog_detail.html", {"post": post})


@role_required("agent", "admin")
def blog_create(request):
    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, "Пост создан")
            return redirect("blog:blog_detail", slug=post.slug)
    else:
        form = PostForm()
    return render(request, "blog/blog_form.html", {"form": form, "is_edit": False})


@role_required("agent", "admin")
def blog_edit(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == "POST":
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "Пост обновлён")
            return redirect("blog:blog_detail", slug=post.slug)
    else:
        form = PostForm(instance=post)
    return render(request, "blog/blog_form.html", {"form": form, "is_edit": True, "post": post})


@role_required("agent", "admin")
def blog_delete(request, pk):
    post = get_object_or_404(Post, pk=pk)
    post.delete()
    messages.success(request, "Пост удалён")
    return redirect("blog:blog_list")
