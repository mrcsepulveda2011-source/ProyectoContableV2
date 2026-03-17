from django.contrib import admin
from .models import Empresa, AuxiliarEmpresa


@admin.register(Empresa)
class EmpresaAdmin(admin.ModelAdmin):
    list_display = ("razon_social", "rut")
    search_fields = ("razon_social", "rut")


@admin.register(AuxiliarEmpresa)
class AuxiliarEmpresaAdmin(admin.ModelAdmin):
    list_display = ("empresa", "rut", "razon_social")
    search_fields = ("rut", "razon_social")