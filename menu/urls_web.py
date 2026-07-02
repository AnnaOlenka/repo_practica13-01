from django.contrib.auth import views as auth_views
from django.urls import path

from . import views_web as views

app_name = 'menu'

urlpatterns = [
    path('', views.menu_list, name='menu_list'),
    path('plato/<slug:slug>/', views.plato_detail, name='plato_detail'),

    path('carrito/', views.cart_detail, name='cart_detail'),
    path('carrito/agregar/<int:plato_id>/', views.cart_add, name='cart_add'),
    path('carrito/actualizar/<int:plato_id>/', views.cart_update, name='cart_update'),
    path('carrito/quitar/<int:plato_id>/', views.cart_remove, name='cart_remove'),
    path('checkout/', views.checkout, name='checkout'),

    path('registro/', views.registro, name='registro'),
    path('login/', auth_views.LoginView.as_view(template_name='menu/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='menu:menu_list'), name='logout'),

    path('mis-pedidos/', views.mis_pedidos, name='mis_pedidos'),
    path('mis-pedidos/<int:pk>/', views.pedido_detail, name='pedido_detail'),

    path('cocina/', views.cocina, name='cocina'),
    path('cocina/<int:pk>/estado/', views.cocina_cambiar_estado, name='cocina_cambiar_estado'),
]
