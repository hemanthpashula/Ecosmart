from django import forms

from .models import Device, Room


class _BootstrapFormMixin:
    """
    Apply Bootstrap 5 classes to generated Django form widgets.
    Keeps templates clean and produces consistent UI across pages.
    """

    def _apply_bootstrap(self):
        for name, field in self.fields.items():
            widget = field.widget
            if isinstance(widget, (forms.CheckboxInput,)):
                widget.attrs["class"] = (widget.attrs.get("class", "") + " form-check-input").strip()
                continue

            if isinstance(widget, (forms.Select, forms.SelectMultiple)):
                base = "form-select"
            else:
                base = "form-control"
            widget.attrs["class"] = (f"{base} {widget.attrs.get('class', '')}").strip()


class DeviceForm(_BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Device
        fields = (
            "name",
            "device_type",
            "location",
            "room",
            "status",
            "power_consumption_watts",
            "assigned_users",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap()
        self.fields["location"].widget.attrs.setdefault("placeholder", "e.g. Building A, Floor 2")
        self.fields["power_consumption_watts"].widget.attrs.setdefault("placeholder", "0")


class RoomForm(_BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Room
        fields = ("name", "floor")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap()
        self.fields["name"].widget.attrs.setdefault("placeholder", "e.g. Lab 1")

