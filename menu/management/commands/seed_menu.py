from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from menu.models import Categoria, ItemPedido, Pedido, Plato


class Command(BaseCommand):
    help = 'Carga datos de ejemplo para el menú digital del restaurante.'

    def handle(self, *args, **options):
        categorias_data = [
            ('Entradas', 'utensils', 0),
            ('Platos de fondo', 'chef-hat', 1),
            ('Postres', 'cake', 2),
            ('Bebidas', 'cup-soda', 3),
        ]
        categorias = {}
        for nombre, icono, orden in categorias_data:
            cat, _ = Categoria.objects.get_or_create(
                nombre=nombre,
                defaults={'slug': slugify(nombre), 'icono': icono, 'orden': orden},
            )
            categorias[nombre] = cat

        platos_data = [
            ('Causa limeña', 'Entradas', 18.50, 10, False, True),
            ('Papa a la huancaína', 'Entradas', 15.00, 8, True, True),
            ('Lomo saltado', 'Platos de fondo', 32.00, 20, False, False),
            ('Ají de gallina', 'Platos de fondo', 28.00, 25, True, False),
            ('Tallarines verdes', 'Platos de fondo', 26.00, 18, False, True),
            ('Suspiro a la limeña', 'Postres', 12.00, 5, False, True),
            ('Mazamorra morada', 'Postres', 10.00, 5, False, True),
            ('Chicha morada', 'Bebidas', 8.00, 3, False, True),
            ('Limonada', 'Bebidas', 7.00, 3, False, True),
        ]
        for nombre, cat_nombre, precio, tiempo, picante, vege in platos_data:
            Plato.objects.get_or_create(
                nombre=nombre,
                defaults={
                    'slug': slugify(nombre),
                    'categoria': categorias[cat_nombre],
                    'precio': precio,
                    'tiempo_preparacion_min': tiempo,
                    'picante': picante,
                    'vegetariano': vege,
                    'disponible': True,
                },
            )

        cliente, created = User.objects.get_or_create(
            username='cliente_demo', defaults={'email': 'cliente@demo.com'}
        )
        if created:
            cliente.set_password('demo12345')
            cliente.save()

        if not Pedido.objects.exists():
            pedido = Pedido.objects.create(cliente=cliente, mesa=5, notas='Sin cebolla')
            lomo = Plato.objects.get(nombre='Lomo saltado')
            chicha = Plato.objects.get(nombre='Chicha morada')
            ItemPedido.objects.create(pedido=pedido, plato=lomo, cantidad=2, precio_unitario=lomo.precio)
            ItemPedido.objects.create(pedido=pedido, plato=chicha, cantidad=2, precio_unitario=chicha.precio)
            pedido.calcular_total()

        self.stdout.write(self.style.SUCCESS('Datos de ejemplo cargados correctamente.'))
