import django_filters as filters

from .models import Pedido, Plato


class PlatoFilter(filters.FilterSet):
    precio_min = filters.NumberFilter(field_name='precio', lookup_expr='gte')
    precio_max = filters.NumberFilter(field_name='precio', lookup_expr='lte')

    class Meta:
        model = Plato
        fields = ['categoria', 'disponible', 'vegetariano', 'picante', 'precio_min', 'precio_max']


class PedidoFilter(filters.FilterSet):
    class Meta:
        model = Pedido
        fields = ['estado', 'mesa']
