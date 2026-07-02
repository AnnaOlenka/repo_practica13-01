from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .cart import Cart
from .forms import CheckoutForm, RegistroForm
from .models import Categoria, ItemPedido, Pedido, Plato


def menu_list(request):
    categorias = Categoria.objects.all()
    platos = Plato.objects.filter(disponible=True).select_related('categoria')

    categoria_slug = request.GET.get('categoria')
    if categoria_slug:
        platos = platos.filter(categoria__slug=categoria_slug)

    q = request.GET.get('q')
    if q:
        platos = platos.filter(nombre__icontains=q)

    return render(request, 'menu/menu_list.html', {
        'categorias': categorias,
        'platos': platos,
        'categoria_activa': categoria_slug,
        'q': q or '',
    })


def plato_detail(request, slug):
    plato = get_object_or_404(Plato, slug=slug)
    relacionados = Plato.objects.filter(categoria=plato.categoria, disponible=True).exclude(pk=plato.pk)[:4]
    return render(request, 'menu/plato_detail.html', {'plato': plato, 'relacionados': relacionados})


@require_POST
def cart_add(request, plato_id):
    plato = get_object_or_404(Plato, id=plato_id, disponible=True)
    cantidad = int(request.POST.get('cantidad', 1))
    Cart(request).add(plato, cantidad=max(cantidad, 1))
    messages.success(request, f'"{plato.nombre}" se añadió al carrito.')
    return redirect(request.POST.get('next') or 'menu:menu_list')


@require_POST
def cart_update(request, plato_id):
    plato = get_object_or_404(Plato, id=plato_id)
    cantidad = int(request.POST.get('cantidad', 1))
    Cart(request).update(plato, cantidad)
    return redirect('menu:cart_detail')


@require_POST
def cart_remove(request, plato_id):
    plato = get_object_or_404(Plato, id=plato_id)
    Cart(request).remove(plato)
    messages.info(request, f'"{plato.nombre}" se quitó del carrito.')
    return redirect('menu:cart_detail')


def cart_detail(request):
    return render(request, 'menu/cart_detail.html', {'cart': Cart(request)})


@login_required
def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.warning(request, 'Tu carrito está vacío.')
        return redirect('menu:menu_list')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            pedido = Pedido.objects.create(
                cliente=request.user,
                mesa=form.cleaned_data['mesa'],
                notas=form.cleaned_data['notas'],
            )
            for item in cart:
                ItemPedido.objects.create(
                    pedido=pedido,
                    plato=item['plato'],
                    cantidad=item['cantidad'],
                    precio_unitario=item['precio'],
                )
            pedido.calcular_total()
            cart.clear()
            messages.success(request, f'Pedido #{pedido.id} registrado correctamente.')
            return redirect('menu:pedido_detail', pk=pedido.pk)
    else:
        form = CheckoutForm()

    return render(request, 'menu/checkout.html', {'form': form, 'cart': cart})


def registro(request):
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Bienvenido, {user.username}.')
            return redirect('menu:menu_list')
    else:
        form = RegistroForm()
    return render(request, 'menu/registro.html', {'form': form})


@login_required
def mis_pedidos(request):
    pedidos = Pedido.objects.filter(cliente=request.user).prefetch_related('items__plato')
    return render(request, 'menu/mis_pedidos.html', {'pedidos': pedidos})


@login_required
def pedido_detail(request, pk):
    if request.user.is_staff:
        pedido = get_object_or_404(Pedido, pk=pk)
    else:
        pedido = get_object_or_404(Pedido, pk=pk, cliente=request.user)
    return render(request, 'menu/pedido_detail.html', {'pedido': pedido})


@user_passes_test(lambda u: u.is_staff, login_url='menu:login')
def cocina(request):
    pedidos = Pedido.objects.exclude(estado__in=['entregado', 'cancelado']) \
        .select_related('cliente').prefetch_related('items__plato')
    return render(request, 'menu/cocina.html', {'pedidos': pedidos, 'estados': Pedido.ESTADO_CHOICES})


@user_passes_test(lambda u: u.is_staff, login_url='menu:login')
@require_POST
def cocina_cambiar_estado(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk)
    nuevo_estado = request.POST.get('estado')
    if nuevo_estado in dict(Pedido.ESTADO_CHOICES):
        pedido.estado = nuevo_estado
        pedido.save(update_fields=['estado'])
        messages.success(request, f'Pedido #{pedido.id} → {pedido.get_estado_display()}')
    return redirect('menu:cocina')
