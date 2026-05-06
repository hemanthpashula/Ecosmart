from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from users.mixins import AdminRequiredMixin

from .forms import AlertForm
from .models import Alert


class AlertListView(LoginRequiredMixin, ListView):
    model = Alert
    template_name = "alerts/alert_list.html"
    context_object_name = "alerts"
    paginate_by = 10

    def get_queryset(self):
        return Alert.objects.order_by("-created_at")


class AlertCreateView(AdminRequiredMixin, LoginRequiredMixin, CreateView):
    model = Alert
    form_class = AlertForm
    template_name = "alerts/alert_form.html"
    success_url = reverse_lazy("alerts:list")


class AlertUpdateView(AdminRequiredMixin, LoginRequiredMixin, UpdateView):
    model = Alert
    form_class = AlertForm
    template_name = "alerts/alert_form.html"
    success_url = reverse_lazy("alerts:list")


class AlertDeleteView(AdminRequiredMixin, LoginRequiredMixin, DeleteView):
    model = Alert
    template_name = "alerts/alert_confirm_delete.html"
    success_url = reverse_lazy("alerts:list")

