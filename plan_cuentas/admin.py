from django.contrib import admin

from .models import CuentaPlantilla, CuentaEmpresa


@admin.register(CuentaPlantilla)
class CuentaPlantillaAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nombre", "tipo", "naturaleza", "nivel", "parent", "activa")
    list_filter = ("tipo", "naturaleza", "activa", "nivel")
    search_fields = ("codigo", "nombre")
    ordering = ("codigo",)
    autocomplete_fields = ("parent",)


@admin.register(CuentaEmpresa)
class CuentaEmpresaAdmin(admin.ModelAdmin):
    list_display = (
        "empresa",
        "codigo",
        "nombre",
        "tipo",
        "naturaleza",
        "nivel",
        "parent",
        "activa",
        "origen_plantilla",
    )
    list_filter = ("tipo", "naturaleza", "activa", "nivel", "empresa")
    search_fields = ("codigo", "nombre", "empresa__razon_social", "empresa__rut")
    ordering = ("empresa", "codigo")
    autocomplete_fields = ("empresa", "parent", "origen_plantilla")
