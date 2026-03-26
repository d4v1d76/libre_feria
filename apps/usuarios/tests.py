"""
Tests para la app de Usuarios
"""

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

Usuario = get_user_model()


class UsuarioModelTest(TestCase):
    """Tests para el modelo Usuario"""
    
    def setUp(self):
        self.usuario_data = {
            'email': 'test@email.com',
            'nombre': 'Test',
            'apellido': 'Usuario',
            'password': 'test123',
            'rol': 'cliente'
        }
    
    def test_crear_usuario(self):
        """Test para crear un usuario"""
        usuario = Usuario.objects.create_user(
            email=self.usuario_data['email'],
            password=self.usuario_data['password'],
            nombre=self.usuario_data['nombre'],
            apellido=self.usuario_data['apellido']
        )
        
        self.assertEqual(usuario.email, self.usuario_data['email'])
        self.assertEqual(usuario.nombre, self.usuario_data['nombre'])
        self.assertEqual(usuario.apellido, self.usuario_data['apellido'])
        self.assertEqual(usuario.rol, 'cliente')
        self.assertTrue(usuario.is_active)
        self.assertFalse(usuario.is_staff)
    
    def test_crear_superuser(self):
        """Test para crear un superusuario"""
        admin = Usuario.objects.create_superuser(
            email='admin@email.com',
            password='admin123',
            nombre='Admin',
            apellido='Principal'
        )
        
        self.assertEqual(admin.email, 'admin@email.com')
        self.assertEqual(admin.rol, 'admin')
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)
    
    def test_email_obligatorio(self):
        """Test que el email es obligatorio"""
        with self.assertRaises(ValueError):
            Usuario.objects.create_user(
                email='',
                password='test123',
                nombre='Test',
                apellido='Usuario'
            )
    
    def test_get_full_name(self):
        """Test para el nombre completo"""
        usuario = Usuario.objects.create_user(
            email='test2@email.com',
            password='test123',
            nombre='Juan',
            apellido='Pérez'
        )
        
        self.assertEqual(usuario.get_full_name(), 'Juan Pérez')
    
    def test_get_short_name(self):
        """Test para el nombre corto"""
        usuario = Usuario.objects.create_user(
            email='test3@email.com',
            password='test123',
            nombre='Maria',
            apellido='González'
        )
        
        self.assertEqual(usuario.get_short_name(), 'Maria')
    
    def test_es_cliente(self):
        """Test para verificar si es cliente"""
        cliente = Usuario.objects.create_user(
            email='cliente@email.com',
            password='test123',
            nombre='Cliente',
            apellido='Test',
            rol='cliente'
        )
        
        self.assertTrue(cliente.es_cliente())
        self.assertFalse(cliente.es_vendedor())
        self.assertFalse(cliente.es_admin())
    
    def test_es_vendedor(self):
        """Test para verificar si es vendedor"""
        vendedor = Usuario.objects.create_user(
            email='vendedor@email.com',
            password='test123',
            nombre='Vendedor',
            apellido='Test',
            rol='vendedor'
        )
        
        self.assertTrue(vendedor.es_vendedor())
        self.assertFalse(vendedor.es_cliente())
        self.assertFalse(vendedor.es_admin())
    
    def test_es_admin(self):
        """Test para verificar si es admin"""
        admin = Usuario.objects.create_user(
            email='admin2@email.com',
            password='test123',
            nombre='Admin',
            apellido='Test',
            rol='admin'
        )
        
        self.assertTrue(admin.es_admin())
        self.assertFalse(admin.es_cliente())
        self.assertFalse(admin.es_vendedor())


class UsuarioVistasTest(TestCase):
    """Tests para las vistas de usuarios"""
    
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            email='test@email.com',
            password='test123',
            nombre='Test',
            apellido='Usuario'
        )
    
    def test_registro_get(self):
        """Test para la vista de registro (GET)"""
        response = self.client.get(reverse('registro'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'usuarios/registro.html')
    
    def test_login_get(self):
        """Test para la vista de login (GET)"""
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'usuarios/login.html')
    
    def test_login_post(self):
        """Test para la vista de login (POST)"""
        response = self.client.post(reverse('login'), {
            'username': 'test@email.com',
            'password': 'test123'
        })
        
        self.assertRedirects(response, reverse('inicio'))
    
    def test_logout(self):
        """Test para la vista de logout"""
        self.client.login(email='test@email.com', password='test123')
        response = self.client.get(reverse('logout'))
        
        self.assertRedirects(response, reverse('inicio'))
    
    def test_perfil_requiere_login(self):
        """Test que la vista de perfil requiere login"""
        response = self.client.get(reverse('perfil'))
        
        self.assertRedirects(response, '/usuarios/login/?next=/usuarios/perfil/')
