from django.urls import path
from . import views
from .views import (
    home,
    empresa_crear,
    empresa_editar,
    empresa_eliminar,
    empresa_entrar,
    empresa_menu,
    empresa_salir,
)

urlpatterns = [
    path('', home, name='home'),

    path('empresa/', empresa_menu, name='empresa_menu'),
    path('empresa/salir/', empresa_salir, name='empresa_salir'),
    path('crear/', empresa_crear, name='empresa_crear'),

    path('<int:empresa_id>/entrar/', empresa_entrar, name='empresa_entrar'),
    path('<int:empresa_id>/editar/', empresa_editar, name='empresa_editar'),
    path('<int:empresa_id>/eliminar/', empresa_eliminar, name='empresa_eliminar'),

    path(
        '<int:empresa_id>/eliminar-con-todo/',
        views.empresa_eliminar_con_todo,
        name='empresa_eliminar_con_todo'
    ),
]
