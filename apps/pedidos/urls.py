from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_pedidos, name='lista_pedidos'),
    path('crear/', views.crear_pedido, name='crear_pedido'),
    path('<int:pk>/', views.detalle_pedido, name='detalle_pedido'),
    path('<int:pk>/cancelar/', views.cancelar_pedido, name='cancelar_pedido'),
    path('admin/<int:pk>/actualizar/', views.actualizar_estado_pedido, name='actualizar_estado_pedido'),
]
