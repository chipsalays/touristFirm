from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db import transaction

from core.decorators import role_required

User = get_user_model()


@role_required("admin")
def user_list(request):
    users = User.objects.all().order_by("-date_joined")
    return render(request, "adminpanel/user_list.html", {
        "users": users,
        "role_choices": User.ROLE_CHOICES,
    })


@role_required("admin")
def change_role(request, pk):
    user = get_object_or_404(User, pk=pk)

    if request.user.id == user.id:
        messages.error(request, "Нельзя изменить собственную роль")
        return redirect("adminpanel:user_list")

    new_role = request.POST.get("role")
    if new_role in dict(User.ROLE_CHOICES):
        user.role = new_role
        user.save()
        messages.success(request, f"Роль пользователя {user.username} изменена на {user.get_role_display()}")
    else:
        messages.error(request, "Недопустимая роль")

    return redirect("adminpanel:user_list")


@role_required("admin")
def toggle_active(request, pk):
    user = get_object_or_404(User, pk=pk)

    if request.user.id == user.id:
        messages.error(request, "Нельзя заблокировать собственный аккаунт")
        return redirect("adminpanel:user_list")

    with transaction.atomic():
        user.is_active = not user.is_active
        user.save()

    status = "заблокирован" if not user.is_active else "разблокирован"
    messages.success(request, f"Пользователь {user.username} {status}")

    return redirect("adminpanel:user_list")
