"""
Tests para la app de Carrito
"""

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from apps.catalogo.models import Categoria, Producto
from apps.carrito.models import Carrito, CarritoItem

Usuario = get_user_model()


class CarritoModelTest(TestCase):
    """Tests para el modelo Carrito"""
    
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
        
        self.carrito = Carrito.objects.create(
            id_usuario=self.usuario
        )
    
    def test_crear_carrito(self):
        """Test para crear un carrito"""
        self.assertIsNotNone(self.carrito)
        self.assertTrue(self.carrito.activo)
    
    def test_carrito_str(self):
        """Test para el método __str__"""
        self.assertIn('Cliente', str(self.carrito))
    
    def test_obtener_total(self):
        """Test para calcular el total del carrito"""
        CarritoItem.objects.create(
            id_carrito=self.carrito,
            id_producto=self.producto,
            cantidad=2
        )
        
        self.assertEqual(self.carrito.obtener_total(), 200)
    
    def test_obtener_cantidad_items(self):
        """Test para contar items del carrito"""
        CarritoItem.objects.create(
            id_carrito=self.carrito,
            id_producto=self.producto,
            cantidad=2
        )
        
        self.assertEqual(self.carrito.obtener_cantidad_items(), 2)
    
    def test_carrito_vacio(self):
        """Test para verificar si el carrito está vacío"""
        self.assertTrue(self.carrito.esta_vacio())
        
        CarritoItem.objects.create(
            id_carrito=self.carrito,
            id_producto=self.producto,
            cantidad=1
        )
        
        self.assertFalse(self.carrito.esta_vacio())


class CarritoItemModelTest(TestCase):
    """Tests para el modelo CarritoItem"""
    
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
        
        self.carrito = Carrito.objects.create(
            id_usuario=self.usuario
        )
        
        self.item = CarritoItem.objects.create(
            id_carrito=self.carrito,
            id_producto=self.producto,
            cantidad=2
        )
    
    def test_crear_item(self):
        """Test para crear un item del carrito"""
        self.assertEqual(self.item.cantidad, 2)
        self.assertEqual(self.item.id_producto, self.producto)
    
    def test_item_str(self):
        """Test para el método __str__"""
        self.assertEqual(str(self.item), '2x Producto Test')
    
    def test_subtotal(self):
        """Test para calcular el subtotal"""
        self.assertEqual(self.item.subtotal(), 200)
    
    def test_hay_stock_disponible(self):
        """Test para verificar stock disponible"""
        self.assertTrue(self.item.hay_stock_disponible())
        
        self.producto.stock = 1
        self.producto.save()
        self.assertFalse(self.item.hay_stock_disponible())
    
    def test_item_unico_por_carrito(self):
        """Test que un producto solo puede estar una vez en el carrito"""
        with self.assertRaises(Exception):
            CarritoItem.objects.create(
                id_carrito=self.carrito,
                id_producto=self.producto,
                cantidad=1
            )


class CarritoVistasTest(TestCase):
    """Tests para las vistas del carrito"""
    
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
    
    def test_ver_carrito(self):
        """Test para ver el carrito"""
        response = self.client.get(reverse('ver_carrito'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'carrito/ver_carrito.html')
    
    def test_agregar_al_carrito(self):
        """Test para agregar un producto al carrito"""
        response = self.client.post(reverse('agregar_al_carrito', args=[self.producto.pk]), {
            'cantidad': 2
        })
        
        self.assertRedirects(response, reverse('ver_carrito'))
        
        carrito = Carrito.objects.get(session_key=self.client.session.session_key)
        self.assertEqual(carrito.carritoitem_set.count(), 1)
        self.assertEqual(carrito.carritoitem_set.first().cantidad, 2)
