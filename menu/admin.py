from django.contrib import admin

from .models import Categoria, ItemPedido, Pedido, Plato


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'slug', 'orden')
    prepopulated_fields = {'slug': ('nombre',)}


@admin.register(Plato)
class PlatoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'categoria', 'precio', 'disponible', 'vegetariano', 'picante')
    list_filter = ('categoria', 'disponible', 'vegetariano', 'picante')
    search_fields = ('nombre', 'descripcion')
    prepopulated_fields = {'slug': ('nombre',)}


class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 1


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ('id', 'cliente', 'mesa', 'estado', 'total', 'creado')
    list_filter = ('estado',)
    inlines = [ItemPedidoInline]
