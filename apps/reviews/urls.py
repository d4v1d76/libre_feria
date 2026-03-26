from django.urls import path
from . import views

urlpatterns = [
    path('crear/<int:producto_id>/', views.crear_resena, name='crear_resena'),
    path('util/<int:resena_id>/', views.marcar_util, name='marcar_util'),
    path('aprobar/<int:resena_id>/', views.aprobar_resena, name='aprobar_resena'),
    path('responder/<int:resena_id>/', views.responder_resena, name='responder_resena'),
]
