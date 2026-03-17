from django.contrib import admin
from .models import PlanCuenta, Comprobante, ComprobanteLinea, Imputacion

@admin.register(PlanCuenta)
class PlanCuentaAdmin(admin.ModelAdmin):
    list_display = ('empresa', 'codigo', 'nombre', 'usa_auxiliar', 'tipo_auxiliar')
    list_filter = ('empresa', 'usa_auxiliar', 'tipo_auxiliar')
    search_fields = ('codigo', 'nombre')

class ComprobanteLineaInline(admin.TabularInline):
    model = ComprobanteLinea
    extra = 1

@admin.register(Comprobante)
class ComprobanteAdmin(admin.ModelAdmin):
    list_display = ('empresa', 'numero', 'fecha', 'estado')
    list_filter = ('empresa', 'estado')
    inlines = [ComprobanteLineaInline]

@admin.register(Imputacion)
class ImputacionAdmin(admin.ModelAdmin):
    list_display = ('linea', 'documento', 'monto')
