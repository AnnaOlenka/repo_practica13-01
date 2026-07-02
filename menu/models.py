from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Categoria(models.Model):
    """Categoría del menú: Entradas, Platos de fondo, Postres, Bebidas..."""

    nombre = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    icono = models.CharField(
        max_length=50,
        blank=True,
        help_text="Nombre de icono SVG (ej. 'utensils', 'cup-soda', 'cake').",
    )
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name_plural = 'Categorías'
        ordering = ['orden', 'nombre']

    def __str__(self):
        return self.nombre


class Plato(models.Model):
    """Ítem del menú digital."""

    categoria = models.ForeignKey(
        Categoria, on_delete=models.CASCADE, related_name='platos'
    )
    nombre = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    descripcion = models.TextField(blank=True)
    precio = models.DecimalField(
        max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))]
    )
    tiempo_preparacion_min = models.PositiveSmallIntegerField(
        default=15, help_text='Tiempo estimado de preparación en minutos.'
    )
    picante = models.BooleanField(default=False)
    vegetariano = models.BooleanField(default=False)
    disponible = models.BooleanField(default=True)
    imagen = models.ImageField(upload_to='platos/', blank=True, null=True)
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['categoria__orden', 'nombre']

    def __str__(self):
        return self.nombre

    @property
    def precio_con_igv(self):
        return round(self.precio * Decimal('1.18'), 2)


class Pedido(models.Model):
    """Pedido realizado por un cliente para una mesa."""

    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('en_preparacion', 'En preparación'),
        ('listo', 'Listo para servir'),
        ('entregado', 'Entregado'),
        ('cancelado', 'Cancelado'),
    ]

    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='pedidos'
    )
    mesa = models.PositiveSmallIntegerField()
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='pendiente')
    notas = models.CharField(max_length=300, blank=True)
    total = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-creado']

    def __str__(self):
        return f'Pedido #{self.pk} — Mesa {self.mesa}'

    def calcular_total(self):
        self.total = sum(item.subtotal() for item in self.items.all()) or Decimal('0')
        self.save(update_fields=['total'])


class ItemPedido(models.Model):
    """Línea de un pedido: un plato + cantidad."""

    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='items')
    plato = models.ForeignKey(Plato, on_delete=models.PROTECT, related_name='items_pedido')
    cantidad = models.PositiveSmallIntegerField(default=1)
    precio_unitario = models.DecimalField(max_digits=8, decimal_places=2)
    notas = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ['id']

    def subtotal(self):
        return self.precio_unitario * self.cantidad

    def __str__(self):
        return f'{self.cantidad}x {self.plato.nombre}'
