from django.urls import path
from . import views

app_name = "sii"

urlpatterns = [
    path("", views.inicio_rut_cuentas, name="inicio_rut_cuentas"),
    path("carga-masiva-rut/", views.carga_masiva_rut, name="carga_masiva_rut"),
    path("listado-rut-cuentas/", views.listado_rut_cuentas, name="listado_rut_cuentas"),
    path("editar-rut-cuenta/<int:pk>/", views.editar_rut_cuenta, name="editar_rut_cuenta"),
]