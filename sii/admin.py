from django.contrib import admin
from .models import ArchivoSII, RutCuentaMap


@admin.register(ArchivoSII)
class ArchivoSIIAdmin(admin.ModelAdmin):
    list_display = ("id", "empresa", "nombre_archivo", "tipo", "estado", "fecha_subida")
    list_filter = ("tipo", "estado", "empresa")
    search_fields = ("nombre_archivo",)


@admin.register(RutCuentaMap)
class RutCuentaMapAdmin(admin.ModelAdmin):
    list_display = ("id", "empresa", "rut", "nombre", "cuenta_contable", "activo", "created_at")
    list_filter = ("empresa", "activo")
    search_fields = ("rut", "nombre")