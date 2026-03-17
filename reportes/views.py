from __future__ import annotations

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Sum

from contabilidad.models import Comprobante
from contabilidad.empresa_activa import empresa_activa_required, get_empresa_activa


# -----------------------------
# MENÚ DE REPORTES
# -----------------------------
@login_required
def menu_reportes(request):
    empresa = get_empresa_activa(request)

    return render(
        request,
        "reportes/menu_reportes.html",
        {
            "empresa": empresa,
        },
    )


# -----------------------------
# LIBRO DIARIO
# -----------------------------
@login_required
@empresa_activa_required
def libro_diario(request):
    empresa = get_empresa_activa(request)

    comprobantes = (
        Comprobante.objects
        .filter(empresa=empresa, estado="confirmado")
        .prefetch_related("lineas__cuenta")
        .order_by("fecha", "numero")
    )

    return render(
        request,
        "reportes/libro_diario.html",
        {
            "empresa": empresa,
            "comprobantes": comprobantes,
        },
    )


# -----------------------------
# BALANCE
# -----------------------------
@login_required
@empresa_activa_required
def balance(request):
    empresa = get_empresa_activa(request)

    return render(
        request,
        "reportes/balance.html",
        {
            "empresa": empresa,
        },
    )