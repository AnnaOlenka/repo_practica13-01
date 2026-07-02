from decimal import Decimal

from rest_framework import serializers

from .models import Categoria, ItemPedido, Pedido, Plato


class CategoriaSerializer(serializers.HyperlinkedModelSerializer):
    """Representación hipervinculada (HATEOAS): expone 'url' propio y el
    listado de platos de la categoría como enlaces, no como IDs sueltos."""

    total_platos = serializers.SerializerMethodField()

    class Meta:
        model = Categoria
        fields = ['id', 'url', 'nombre', 'slug', 'descripcion', 'icono', 'orden', 'total_platos']
        extra_kwargs = {
            'url': {'view_name': 'categoria-detail', 'lookup_field': 'pk'},
        }

    def get_total_platos(self, obj):
        return obj.platos.count()


class PlatoSerializer(serializers.ModelSerializer):
    """Serializador de Plato: campos derivados de solo lectura y validación
    de precio. 'creado'/'actualizado' son read-only por definición del
    modelo (auto_now_add / auto_now)."""

    categoria_nombre = serializers.ReadOnlyField(source='categoria.nombre')
    precio_con_igv = serializers.SerializerMethodField()

    class Meta:
        model = Plato
        fields = [
            'id', 'categoria', 'categoria_nombre', 'nombre', 'slug', 'descripcion',
            'precio', 'precio_con_igv', 'tiempo_preparacion_min', 'picante',
            'vegetariano', 'disponible', 'imagen', 'creado', 'actualizado',
        ]
        read_only_fields = ['creado', 'actualizado']

    def get_precio_con_igv(self, obj):
        return str(obj.precio_con_igv)

    def validate_precio(self, value):
        if value <= 0:
            raise serializers.ValidationError('El precio debe ser mayor a 0.')
        return value


class ItemPedidoSerializer(serializers.ModelSerializer):
    plato_nombre = serializers.ReadOnlyField(source='plato.nombre')
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = ItemPedido
        fields = ['id', 'plato', 'plato_nombre', 'cantidad', 'precio_unitario', 'notas', 'subtotal']
        read_only_fields = ['precio_unitario']

    def get_subtotal(self, obj):
        return str(obj.subtotal())

    def validate_cantidad(self, value):
        if value < 1:
            raise serializers.ValidationError('La cantidad debe ser al menos 1.')
        return value


class PedidoSerializer(serializers.ModelSerializer):
    """Serializador con validación anidada: valida cada ítem del pedido
    (plato disponible, cantidad válida) antes de persistir. El cliente no
    se recibe del payload -> se asigna en la vista desde request.user."""

    cliente_username = serializers.ReadOnlyField(source='cliente.username')
    items = ItemPedidoSerializer(many=True)

    class Meta:
        model = Pedido
        fields = [
            'id', 'cliente', 'cliente_username', 'mesa', 'estado', 'notas',
            'total', 'items', 'creado', 'actualizado',
        ]
        read_only_fields = ['cliente', 'total', 'creado', 'actualizado']

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError('El pedido debe contener al menos un ítem.')
        return items

    def validate(self, attrs):
        """Validación anidada: cada plato referenciado debe existir y
        estar disponible antes de aceptar el pedido completo."""
        items = attrs.get('items', [])
        for item in items:
            plato = item['plato']
            if not plato.disponible:
                raise serializers.ValidationError(
                    {'items': f'El plato "{plato.nombre}" no está disponible actualmente.'}
                )
        return attrs

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        pedido = Pedido.objects.create(**validated_data)
        for item_data in items_data:
            item_data.pop('precio_unitario', None)
            ItemPedido.objects.create(
                pedido=pedido,
                precio_unitario=item_data['plato'].precio,
                **item_data,
            )
        pedido.calcular_total()
        return pedido

    def update(self, instance, validated_data):
        items_data = validated_data.pop('items', None)
        instance.mesa = validated_data.get('mesa', instance.mesa)
        instance.estado = validated_data.get('estado', instance.estado)
        instance.notas = validated_data.get('notas', instance.notas)
        instance.save()

        if items_data is not None:
            instance.items.all().delete()
            for item_data in items_data:
                item_data.pop('precio_unitario', None)
                ItemPedido.objects.create(
                    pedido=instance,
                    precio_unitario=item_data['plato'].precio,
                    **item_data,
                )
            instance.calcular_total()
        return instance
