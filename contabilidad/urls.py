from django.urls import path
from .views import (
    comprobantes_lista,
    comprobantes_nuevo,
    comprobantes_editar,
    comprobantes_eliminar,
    comprobantes_imprimir,
    comprobantes_confirmar,
    comprobantes_volver_borrador,
    plancuentas_lista,
)

urlpatterns = [
    path("comprobantes/", comprobantes_lista, name="comprobantes_lista"),
    path("comprobantes/nuevo/", comprobantes_nuevo, name="comprobantes_nuevo"),
    path("comprobantes/<int:comprobante_id>/editar/", comprobantes_editar, name="comprobantes_editar"),
    path("comprobantes/<int:comprobante_id>/eliminar/", comprobantes_eliminar, name="comprobantes_eliminar"),
    path("comprobantes/<int:comprobante_id>/imprimir/", comprobantes_imprimir, name="comprobantes_imprimir"),

    # ESTADO (endpoints dedicados)
    path("comprobantes/<int:comprobante_id>/confirmar/", comprobantes_confirmar, name="comprobantes_confirmar"),
    path("comprobantes/<int:comprobante_id>/borrador/", comprobantes_volver_borrador, name="comprobantes_volver_borrador"),

    path("plancuentas/", plancuentas_lista, name="plancuentas_lista"),
]
