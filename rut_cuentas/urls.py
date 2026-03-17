from django.urls import path
from .views import carga_masiva_rut, listado_rut

app_name = "rut_cuentas"

urlpatterns = [
    path("carga-masiva/", carga_masiva_rut, name="carga_masiva_rut"),
    path("listado/", listado_rut, name="listado_rut"),
]