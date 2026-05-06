from .permissions import is_admin


def ecosmart_flags(request):
    return {"is_admin": is_admin(request.user)}

