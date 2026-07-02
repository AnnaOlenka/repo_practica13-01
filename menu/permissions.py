from rest_framework import permissions


class EsPropietarioOAdmin(permissions.BasePermission):
    """Un pedido solo puede ser leído/modificado por su propio cliente o
    por un usuario staff. La creación exige estar autenticado (se valida
    vía DEFAULT_PERMISSION_CLASSES + IsAuthenticated en el ViewSet)."""

    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True
        return obj.cliente_id == request.user.id


class SoloLecturaOStaff(permissions.BasePermission):
    """Cualquiera puede leer el menú (categorías/platos); solo el staff
    puede crear, editar o eliminar."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_staff)
