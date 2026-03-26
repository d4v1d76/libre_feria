from django.urls import path
from . import views

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('catalogo/', views.lista_productos, name='lista_productos'),
    path('catalogo/<int:pk>/', views.detalle_producto, name='detalle_producto'),
    path('catalogo/crear/', views.crear_producto, name='crear_producto'),
    path('catalogo/editar/<int:pk>/', views.editar_producto, name='editar_producto'),
    path('catalogo/eliminar/<int:pk>/', views.eliminar_producto, name='eliminar_producto'),
    path('categorias/', views.lista_categorias, name='lista_categorias'),
    path('categorias/<int:pk>/', views.productos_por_categoria, name='productos_por_categoria'),
    path('buscar/', views.buscar_productos, name='buscar_productos'),
    path('exportar-pedidos/', views.exportar_pedidos_csv, name='exportar_pedidos_csv'),
]
