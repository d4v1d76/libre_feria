"""
Tests para la app de Pedidos
"""

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from apps.catalogo.models import Categoria, Producto
from apps.carrito.models import Carrito, CarritoItem
from apps.pedidos.models import Pedido, DetallePedido

Usuario = get_user_model()


class PedidoModelTest(TestCase):
    """Tests para el modelo Pedido"""
    
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            email='cliente@test.com',
            password='test123',
            nombre='Cliente',
            apellido='Test'
        )
        
        self.categoria = Categoria.objects.create(
            nombre='Test Categoría',
            descripcion='Descripción'
        )
        
        self.producto = Producto.objects.create(
            nombre='Producto Test',
            descripcion='Descripción',
            precio=100,
            stock=50,
            categoria=self.categoria,
            vendedor=self.usuario
        )
        
        self.pedido = Pedido.objects.create(
            id_usuario=self.usuario,
            total=200,
            direccion_envio='Calle Test 123',
            estado='pendiente'
        )
    
    def test_crear_pedido(self):
        """Test para crear un pedido"""
        self.assertIsNotNone(self.pedido.numero_pedido)
        self.assertEqual(self.pedido.estado, 'pendiente')
        self.assertEqual(self.pedido.total, 200)
    
    def test_pedido_str(self):
        """Test para el método __str__"""
        self.assertIn(self.pedido.numero_pedido, str(self.pedido))
    
    def test_generar_numero_pedido(self):
        """Test para generar número de pedido único"""
        numero = self.pedido.numero_pedido
        self.assertTrue(numero.startswith('PED-'))
    
    def test_cancelar_pedido(self):
        """Test para cancelar un pedido"""
        DetallePedido.objects.create(
            id_pedido=self.pedido,
            id_producto=self.producto,
            cantidad=2,
            precio_unitario=100
        )
        
        self.producto.stock = 48  # 50 - 2
        self.producto.save()
        
        resultado = self.pedido.cancelar_pedido()
        
        self.assertTrue(resultado)
        self.assertEqual(self.pedido.estado, 'cancelado')
        self.assertEqual(Producto.objects.get(pk=self.producto.pk).stock, 50)
    
    def test_no_cancelar_pedido_enviado(self):
        """Test que no se puede cancelar un pedido enviado"""
        self.pedido.estado = 'enviado'
        self.pedido.save()
        
        resultado = self.pedido.cancelar_pedido()
        
        self.assertFalse(resultado)


class DetallePedidoModelTest(TestCase):
    """Tests para el modelo DetallePedido"""
    
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            email='cliente@test.com',
            password='test123',
            nombre='Cliente',
            apellido='Test'
        )
        
        self.categoria = Categoria.objects.create(
            nombre='Test Categoría',
            descripcion='Descripción'
        )
        
        self.producto = Producto.objects.create(
            nombre='Producto Test',
            descripcion='Descripción',
            precio=100,
            stock=50,
            categoria=self.categoria,
            vendedor=self.usuario
        )
        
        self.pedido = Pedido.objects.create(
            id_usuario=self.usuario,
            total=200,
            direccion_envio='Calle Test 123',
            estado='pendiente'
        )
        
        self.detalle = DetallePedido.objects.create(
            id_pedido=self.pedido,
            id_producto=self.producto,
            cantidad=2,
            precio_unitario=100
        )
    
    def test_crear_detalle(self):
        """Test para crear un detalle de pedido"""
        self.assertEqual(self.detalle.cantidad, 2)
        self.assertEqual(self.detalle.precio_unitario, 100)
    
    def test_detalle_str(self):
        """Test para el método __str__"""
        self.assertIn('2x Producto Test', str(self.detalle))
    
    def test_subtotal_automatico(self):
        """Test que el subtotal se calcula automáticamente"""
        self.assertEqual(self.detalle.subtotal, 200)


class PedidosVistasTest(TestCase):
    """Tests para las vistas de pedidos"""
    
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            email='cliente@test.com',
            password='test123',
            nombre='Cliente',
            apellido='Test'
        )
        
        self.pedido = Pedido.objects.create(
            id_usuario=self.usuario,
            total=200,
            direccion_envio='Calle Test 123',
            estado='pendiente'
        )
    
    def test_lista_pedidos_requiere_login(self):
        """Test que la vista de lista de pedidos requiere login"""
        response = self.client.get(reverse('lista_pedidos'))
        
        self.assertRedirects(response, '/usuarios/login/?next=/pedidos/')
    
    def test_lista_pedidos(self):
        """Test para la vista de lista de pedidos"""
        self.client.login(email='cliente@test.com', password='test123')
        
        response = self.client.get(reverse('lista_pedidos'))
        
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.pedido, response.context['pedidos'])
    
    def test_detalle_pedido(self):
        """Test para la vista de detalle de pedido"""
        self.client.login(email='cliente@test.com', password='test123')
        
        response = self.client.get(reverse('detalle_pedido', args=[self.pedido.pk]))
        
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'pedidos/detalle_pedido.html')
        self.assertEqual(response.context['pedido'], self.pedido)
    
    def test_crear_pedido_requiere_login(self):
        """Test que la vista de crear pedido requiere login"""
        response = self.client.get(reverse('crear_pedido'))
        
        self.assertRedirects(response, '/usuarios/login/?next=/pedidos/crear/')
