from django.contrib import messages
from django.shortcuts import redirect

from .permissions import is_admin


class AdminRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        if not is_admin(request.user):
            messages.error(request, "Admin access required.")
            return redirect("dashboard:home")
        return super().dispatch(request, *args, **kwargs)

