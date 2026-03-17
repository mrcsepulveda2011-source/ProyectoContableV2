from django.urls import path
from .views import documentos_lista

urlpatterns = [
    path('', documentos_lista, name='documentos_lista'),
]
