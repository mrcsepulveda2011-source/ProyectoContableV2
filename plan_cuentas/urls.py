from django.urls import path
from . import views
from . import views_cuentas_empresa

urlpatterns = [
    # Plan Maestro (plantilla global)
    path("plan-maestro/", views.plan_maestro_lista, name="plan_maestro_lista"),
    path("plan-maestro/crear/", views.plan_maestro_crear, name="plan_maestro_crear"),
    path("plan-maestro/<int:pk>/editar/", views.plan_maestro_editar, name="plan_maestro_editar"),
    path("plan-maestro/<int:pk>/eliminar/", views.plan_maestro_eliminar, name="plan_maestro_eliminar"),

    # Plan por Empresa (CuentaEmpresa) - empresa activa
    path("cuentas/", views_cuentas_empresa.cuentas_empresa_lista, name="cuentas_empresa_lista"),
    path("cuentas/crear/", views_cuentas_empresa.cuenta_empresa_crear, name="cuenta_empresa_crear"),
    path("cuentas/<int:pk>/editar/", views_cuentas_empresa.cuenta_empresa_editar, name="cuenta_empresa_editar"),
    path("cuentas/<int:pk>/inhabilitar/", views_cuentas_empresa.cuenta_empresa_inhabilitar, name="cuenta_empresa_inhabilitar"),
    path("cuentas/<int:pk>/eliminar/", views_cuentas_empresa.cuenta_empresa_eliminar, name="cuenta_empresa_eliminar"),
]
