from django.urls import path
from . import views

urlpatterns = [
    path('vendedor/', views.dashboard_vendedor, name='dashboard_vendedor'),
    path('admin/', views.dashboard_admin, name='dashboard_admin'),
]
