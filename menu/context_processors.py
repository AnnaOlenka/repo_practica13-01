from .cart import Cart


def carrito_count(request):
    return {'carrito_count': len(Cart(request))}
