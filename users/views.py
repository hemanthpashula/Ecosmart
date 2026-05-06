from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import Group
from django.shortcuts import redirect, render

from .forms import RegistrationForm


def register(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            user_group, _ = Group.objects.get_or_create(name="User")
            user.groups.add(user_group)
            # Multiple auth backends are configured (Axes + ModelBackend).
            # For freshly created users, specify backend explicitly.
            login(request, user, backend="django.contrib.auth.backends.ModelBackend")
            messages.success(request, "Welcome to EcoSmart.")
            return redirect("dashboard:home")
    else:
        form = RegistrationForm()
    return render(request, "users/register.html", {"form": form})
