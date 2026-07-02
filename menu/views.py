from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from .filters import PedidoFilter, PlatoFilter
from .models import Categoria, Pedido, Plato
from .pagination import PedidoPageNumberPagination, PlatoLimitOffsetPagination
from .permissions import EsPropietarioOAdmin, SoloLecturaOStaff
from .serializers import CategoriaSerializer, PedidoSerializer, PlatoSerializer


class CategoriaViewSet(viewsets.ModelViewSet):
    """CRUD de categorías del menú. Lectura pública, escritura solo staff."""

    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
    permission_classes = [SoloLecturaOStaff]
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['nombre', 'descripcion']
    ordering_fields = ['orden', 'nombre']


class PlatoViewSet(viewsets.ModelViewSet):
    """CRUD del catálogo de platos. Soporta filtrado por categoría,
    disponibilidad, rango de precio, búsqueda y ordering."""

    queryset = Plato.objects.select_related('categoria').all()
    serializer_class = PlatoSerializer
    permission_classes = [SoloLecturaOStaff]
    pagination_class = PlatoLimitOffsetPagination
    filterset_class = PlatoFilter
    search_fields = ['nombre', 'descripcion']
    ordering_fields = ['precio', 'nombre', 'tiempo_preparacion_min', 'creado']

    @action(detail=False, methods=['get'], url_path='disponibles')
    def disponibles(self, request):
        """Endpoint custom: GET /api/v1/platos/disponibles/"""
        qs = self.filter_queryset(self.get_queryset().filter(disponible=True))
        page = self.paginate_queryset(qs)
        serializer = self.get_serializer(page or qs, many=True)
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], url_path='alternar-disponibilidad',
            permission_classes=[permissions.IsAdminUser])
    def alternar_disponibilidad(self, request, pk=None):
        """Endpoint custom: POST /api/v1/platos/{id}/alternar-disponibilidad/"""
        plato = self.get_object()
        plato.disponible = not plato.disponible
        plato.save(update_fields=['disponible'])
        return Response(self.get_serializer(plato).data)


class PedidoViewSet(viewsets.ModelViewSet):
    """CRUD de pedidos. Cada cliente solo ve/gestiona sus propios pedidos;
    el staff ve todos. Throttling con scope propio ('pedidos') para
    proteger contra creación masiva/abuso."""

    serializer_class = PedidoSerializer
    permission_classes = [permissions.IsAuthenticated, EsPropietarioOAdmin]
    pagination_class = PedidoPageNumberPagination
    filterset_class = PedidoFilter
    ordering_fields = ['creado', 'total', 'estado']
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'pedidos'

    def get_queryset(self):
        qs = Pedido.objects.select_related('cliente').prefetch_related('items__plato')
        user = self.request.user
        if user.is_staff:
            return qs
        return qs.filter(cliente=user)

    def perform_create(self, serializer):
        serializer.save(cliente=self.request.user)

    @action(detail=True, methods=['post'], url_path='cambiar-estado',
            permission_classes=[permissions.IsAdminUser])
    def cambiar_estado(self, request, pk=None):
        """Endpoint custom: POST /api/v1/pedidos/{id}/cambiar-estado/
        body: {"estado": "en_preparacion"} — solo staff (ej. cocina)."""
        pedido = self.get_object()
        nuevo_estado = request.data.get('estado')
        estados_validos = dict(Pedido.ESTADO_CHOICES)
        if nuevo_estado not in estados_validos:
            return Response(
                {'estado': f'Valor inválido. Opciones: {list(estados_validos)}'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        pedido.estado = nuevo_estado
        pedido.save(update_fields=['estado'])
        return Response(self.get_serializer(pedido).data)
