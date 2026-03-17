from django.contrib import admin
from .models import Documento


@admin.register(Documento)
class DocumentoAdmin(admin.ModelAdmin):

    list_display = (
        "empresa",
        "tipo",
        "folio",
        "rut",
        "neto",
        "iva",
        "total",
        "saldo",
    )

    list_filter = (
        "empresa",
        "tipo",
    )

    search_fields = (
        "folio",
        "rut",
    )