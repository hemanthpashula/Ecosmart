from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate
from django.dispatch import receiver


@receiver(post_migrate)
def ensure_groups(sender, **kwargs):
    """
    Create RBAC groups and attach coarse permissions.
    This runs after migrations in any environment (dev/prod/CI).
    """
    user_group, _ = Group.objects.get_or_create(name="User")
    admin_group, _ = Group.objects.get_or_create(name="Admin")

    # Admins get all model permissions for our domain apps.
    perms = Permission.objects.filter(
        content_type__app_label__in=["devices", "sensors", "alerts"]
    )
    admin_group.permissions.set(perms)
    admin_group.save()

    # Users intentionally do not receive global model perms; access is enforced in views/APIs.
    user_group.save()

