from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models.deletion import ProtectedError

from empresas.views import _empresa_activa_id
from empresas.models import Empresa
from .models import CuentaEmpresa


@login_required
def cuentas_empresa_lista(request):
    empresa_id = _empresa_activa_id(request)
    if not empresa_id:
        return redirect("home")

    empresa = get_object_or_404(Empresa, id=empresa_id)

    cuentas = (
        CuentaEmpresa.objects
        .filter(empresa=empresa)
        .order_by("codigo")
    )

    return render(
        request,
        "plan_cuentas/cuentas_empresa_lista.html",
        {"empresa": empresa, "cuentas": cuentas},
    )


@login_required
def cuenta_empresa_crear(request):
    empresa_id = _empresa_activa_id(request)
    if not empresa_id:
        return redirect("home")

    empresa = get_object_or_404(Empresa, id=empresa_id)

    if request.method == "POST":
        codigo = (request.POST.get("codigo") or "").strip()
        nombre = (request.POST.get("nombre") or "").strip()
        tipo = (request.POST.get("tipo") or "").strip()
        naturaleza = (request.POST.get("naturaleza") or "").strip()
        nivel = int(request.POST.get("nivel") or 1)
        parent_id = request.POST.get("parent_id") or None
        activa = request.POST.get("activa") == "on"

        # NUEVO: flags por cuenta (empresa decide)
        usa_auxiliar = request.POST.get("usa_auxiliar") == "on"
        requiere_tipo_documento = request.POST.get("requiere_tipo_documento") == "on"
        requiere_numero_documento = request.POST.get("requiere_numero_documento") == "on"

        parent = None
        if parent_id:
            parent = get_object_or_404(CuentaEmpresa, id=parent_id, empresa=empresa)

        CuentaEmpresa.objects.create(
            empresa=empresa,
            codigo=codigo,
            nombre=nombre,
            tipo=tipo,
            naturaleza=naturaleza,
            nivel=nivel,
            parent=parent,
            activa=activa,
            usa_auxiliar=usa_auxiliar,
            requiere_tipo_documento=requiere_tipo_documento,
            requiere_numero_documento=requiere_numero_documento,
        )

        messages.success(request, "Cuenta creada.")
        return redirect("cuentas_empresa_lista")

    padres = CuentaEmpresa.objects.filter(empresa=empresa).order_by("codigo")
    return render(
        request,
        "plan_cuentas/cuenta_empresa_form.html",
        {"empresa": empresa, "padres": padres, "editando": False},
    )


@login_required
def cuenta_empresa_editar(request, pk):
    empresa_id = _empresa_activa_id(request)
    if not empresa_id:
        return redirect("home")

    empresa = get_object_or_404(Empresa, id=empresa_id)
    cuenta = get_object_or_404(CuentaEmpresa, id=pk, empresa=empresa)

    if request.method == "POST":
        cuenta.codigo = (request.POST.get("codigo") or "").strip()
        cuenta.nombre = (request.POST.get("nombre") or "").strip()
        cuenta.tipo = (request.POST.get("tipo") or "").strip()
        cuenta.naturaleza = (request.POST.get("naturaleza") or "").strip()
        cuenta.nivel = int(request.POST.get("nivel") or 1)

        parent_id = request.POST.get("parent_id") or None
        if parent_id:
            cuenta.parent = get_object_or_404(CuentaEmpresa, id=parent_id, empresa=empresa)
        else:
            cuenta.parent = None

        cuenta.activa = request.POST.get("activa") == "on"

        # NUEVO: flags por cuenta (empresa decide)
        cuenta.usa_auxiliar = request.POST.get("usa_auxiliar") == "on"
        cuenta.requiere_tipo_documento = request.POST.get("requiere_tipo_documento") == "on"
        cuenta.requiere_numero_documento = request.POST.get("requiere_numero_documento") == "on"

        cuenta.save()

        messages.success(request, "Cuenta actualizada.")
        return redirect("cuentas_empresa_lista")

    padres = CuentaEmpresa.objects.filter(empresa=empresa).exclude(id=cuenta.id).order_by("codigo")
    return render(
        request,
        "plan_cuentas/cuenta_empresa_form.html",
        {"empresa": empresa, "cuenta": cuenta, "padres": padres, "editando": True},
    )


@login_required
def cuenta_empresa_inhabilitar(request, pk):
    empresa_id = _empresa_activa_id(request)
    if not empresa_id:
        return redirect("home")

    empresa = get_object_or_404(Empresa, id=empresa_id)
    cuenta = get_object_or_404(CuentaEmpresa, id=pk, empresa=empresa)

    if request.method == "POST":
        cuenta.activa = False
        cuenta.save(update_fields=["activa"])
        messages.success(request, "Cuenta inhabilitada.")
        return redirect("cuentas_empresa_lista")

    return render(
        request,
        "plan_cuentas/cuenta_empresa_confirm_inhabilitar.html",
        {"empresa": empresa, "cuenta": cuenta},
    )


@login_required
def cuenta_empresa_eliminar(request, pk):
    """
    Regla B:
    - Solo se borra si NO tiene hijos y NO tiene movimientos.
    - Si tiene movimientos: PROTECT => no se puede borrar.
    - Si tiene hijos: no se borra (debe inhabilitarse primero o reestructurar).
    """
    empresa_id = _empresa_activa_id(request)
    if not empresa_id:
        return redirect("home")

    empresa = get_object_or_404(Empresa, id=empresa_id)
    cuenta = get_object_or_404(CuentaEmpresa, id=pk, empresa=empresa)

    if request.method == "POST":
        if cuenta.hijos.exists():
            messages.error(request, "No se puede eliminar: la cuenta tiene subcuentas. Inhabilítala o reubica sus hijos.")
            return redirect("cuentas_empresa_lista")

        try:
            cuenta.delete()
            messages.success(request, "Cuenta eliminada.")
        except ProtectedError:
            messages.error(request, "No se puede eliminar: la cuenta tiene movimientos. Debes inhabilitarla.")
        return redirect("cuentas_empresa_lista")

    return render(
        request,
        "plan_cuentas/cuenta_empresa_confirm_delete.html",
        {"empresa": empresa, "cuenta": cuenta},
    )
