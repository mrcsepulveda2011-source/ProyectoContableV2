from django.contrib import admin
from .models import RutMaestro
from plan_cuentas.models import CuentaPlantilla


@admin.register(RutMaestro)
class RutMaestroAdmin(admin.ModelAdmin):
    list_display = ("rut", "nombre", "cuenta_contable", "activo")
    list_editable = ("cuenta_contable", "activo")
    search_fields = ("rut", "nombre")
    list_filter = ("activo",)
    ordering = ("rut",)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "cuenta_contable":
            kwargs["queryset"] = (
                CuentaPlantilla.objects
                .filter(nivel=3, activa=True)
                .order_by("codigo")
            )
        return super().formfield_for_foreignkey(db_field, request, **kwargs)