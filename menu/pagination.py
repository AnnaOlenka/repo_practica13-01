from rest_framework.pagination import LimitOffsetPagination, PageNumberPagination


class PedidoPageNumberPagination(PageNumberPagination):
    """Paginación estándar por número de página (usada en Pedidos)."""

    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 50


class PlatoLimitOffsetPagination(LimitOffsetPagination):
    """Paginación por límite/desplazamiento (usada en el catálogo de
    Platos, útil para scroll infinito en un frontend)."""

    default_limit = 12
    max_limit = 60
