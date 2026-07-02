from decimal import Decimal

from .models import Plato

SESSION_KEY = 'carrito'


class Cart:
    """Carrito de compras basado en sesión (independiente de la API DRF,
    usado por el frontend con templates)."""

    def __init__(self, request):
        self.session = request.session
        carrito = self.session.get(SESSION_KEY)
        if carrito is None:
            carrito = self.session[SESSION_KEY] = {}
        self.carrito = carrito

    def add(self, plato, cantidad=1):
        pid = str(plato.id)
        if pid in self.carrito:
            self.carrito[pid]['cantidad'] += cantidad
        else:
            self.carrito[pid] = {'cantidad': cantidad, 'precio': str(plato.precio)}
        self.save()

    def update(self, plato, cantidad):
        pid = str(plato.id)
        if pid in self.carrito:
            if cantidad <= 0:
                del self.carrito[pid]
            else:
                self.carrito[pid]['cantidad'] = cantidad
            self.save()

    def remove(self, plato):
        pid = str(plato.id)
        if pid in self.carrito:
            del self.carrito[pid]
            self.save()

    def clear(self):
        self.session[SESSION_KEY] = {}
        self.save()

    def save(self):
        self.session.modified = True

    def __iter__(self):
        ids = self.carrito.keys()
        platos = Plato.objects.filter(id__in=ids)
        mapa = {str(p.id): p for p in platos}
        for pid, datos in self.carrito.items():
            plato = mapa.get(pid)
            if not plato:
                continue
            cantidad = datos['cantidad']
            precio = Decimal(datos['precio'])
            yield {
                'plato': plato,
                'cantidad': cantidad,
                'precio': precio,
                'subtotal': precio * cantidad,
            }

    def __len__(self):
        return sum(item['cantidad'] for item in self.carrito.values())

    def get_total(self):
        return sum((Decimal(d['precio']) * d['cantidad'] for d in self.carrito.values()), Decimal('0'))
