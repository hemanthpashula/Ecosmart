from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from users.permissions import is_admin
from users.mixins import AdminRequiredMixin

from .forms import DeviceForm, RoomForm
from .models import Device, Room


@login_required
def list_devices(request):
    return DeviceListView.as_view()(request)


class DeviceListView(LoginRequiredMixin, ListView):
    model = Device
    template_name = "devices/device_list.html"
    context_object_name = "devices"
    paginate_by = 10

    def get_queryset(self):
        qs = (
            Device.objects.select_related("room")
            .prefetch_related("assigned_users")
            .order_by("name")
        )
        if not is_admin(self.request.user):
            qs = qs.filter(assigned_users=self.request.user)

        q = (self.request.GET.get("q") or "").strip()
        if q:
            qs = qs.filter(
                Q(name__icontains=q)
                | Q(location__icontains=q)
                | Q(room__name__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = (self.request.GET.get("q") or "").strip()
        ctx["is_admin"] = is_admin(self.request.user)
        return ctx


class DeviceDetailView(LoginRequiredMixin, DetailView):
    model = Device
    template_name = "devices/device_detail.html"
    context_object_name = "device"

    def get_queryset(self):
        qs = Device.objects.select_related("room").prefetch_related("assigned_users")
        if not is_admin(self.request.user):
            qs = qs.filter(assigned_users=self.request.user)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["is_admin"] = is_admin(self.request.user)
        ctx["command_logs"] = self.object.command_logs.select_related("requested_by").order_by("-created_at")[:15]
        return ctx


class DeviceCreateView(AdminRequiredMixin, LoginRequiredMixin, CreateView):
    model = Device
    form_class = DeviceForm
    template_name = "devices/device_form.html"
    success_url = reverse_lazy("devices:list")


class DeviceUpdateView(AdminRequiredMixin, LoginRequiredMixin, UpdateView):
    model = Device
    form_class = DeviceForm
    template_name = "devices/device_form.html"
    success_url = reverse_lazy("devices:list")


class DeviceDeleteView(AdminRequiredMixin, LoginRequiredMixin, DeleteView):
    model = Device
    template_name = "devices/device_confirm_delete.html"
    success_url = reverse_lazy("devices:list")


class RoomListView(AdminRequiredMixin, LoginRequiredMixin, ListView):
    model = Room
    template_name = "devices/room_list.html"
    context_object_name = "rooms"
    paginate_by = 10

    def get_queryset(self):
        return Room.objects.order_by("floor", "name")


class RoomCreateView(AdminRequiredMixin, LoginRequiredMixin, CreateView):
    model = Room
    form_class = RoomForm
    template_name = "devices/room_form.html"
    success_url = reverse_lazy("devices:rooms")


class RoomUpdateView(AdminRequiredMixin, LoginRequiredMixin, UpdateView):
    model = Room
    form_class = RoomForm
    template_name = "devices/room_form.html"
    success_url = reverse_lazy("devices:rooms")


class RoomDeleteView(AdminRequiredMixin, LoginRequiredMixin, DeleteView):
    model = Room
    template_name = "devices/room_confirm_delete.html"
    success_url = reverse_lazy("devices:rooms")

