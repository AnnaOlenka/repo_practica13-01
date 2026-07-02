from rest_framework.routers import DefaultRouter

from .views import CategoriaViewSet, PedidoViewSet, PlatoViewSet

router = DefaultRouter()
router.register(r'categorias', CategoriaViewSet, basename='categoria')
router.register(r'platos', PlatoViewSet, basename='plato')
router.register(r'pedidos', PedidoViewSet, basename='pedido')

urlpatterns = router.urls
