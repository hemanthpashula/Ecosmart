from django import forms

from .models import Alert


class AlertForm(forms.ModelForm):
    class Meta:
        model = Alert
        fields = ("alert_type", "threshold", "severity", "is_active")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs["class"] = (widget.attrs.get("class", "") + " form-check-input").strip()
                continue

            if isinstance(widget, (forms.Select,)):
                base = "form-select"
            else:
                base = "form-control"
            widget.attrs["class"] = (f"{base} {widget.attrs.get('class', '')}").strip()

        self.fields["threshold"].widget.attrs.setdefault("placeholder", "Enter a numeric threshold")

