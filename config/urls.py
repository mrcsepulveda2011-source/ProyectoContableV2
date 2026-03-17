from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("accounts/", include("accounts.urls")),
    path("contabilidad/", include("contabilidad.urls")),
    path("documentos/", include("documentos.urls")),
    path("reportes/", include("reportes.urls")),
    path("plan-cuentas/", include("plan_cuentas.urls")),
    path("sii/", include("sii.urls")),
    path("rut-cuentas/", include("rut_cuentas.urls")),
    path("", include("empresas.urls")),
    path("admin/", admin.site.urls),
]