from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from plan_cuentas.models import CuentaPlantilla
from empresas.views import _es_master


@login_required
def plan_maestro_lista(request):
    if not _es_master(request.user):
        return redirect("home")

    cuentas = CuentaPlantilla.objects.all().order_by("codigo")
    return render(request, "plan_cuentas/plan_maestro_lista.html", {"cuentas": cuentas})


@login_required
def plan_maestro_crear(request):
    if not _es_master(request.user):
        return redirect("home")

    if request.method == "POST":
        codigo = (request.POST.get("codigo") or "").strip()
        nombre = (request.POST.get("nombre") or "").strip()
        tipo = (request.POST.get("tipo") or "").strip()
        naturaleza = (request.POST.get("naturaleza") or "").strip()
        nivel = int(request.POST.get("nivel") or 1)
        parent_id = request.POST.get("parent_id") or None
        activa = request.POST.get("activa") == "on"

        parent = None
        if parent_id:
            parent = get_object_or_404(CuentaPlantilla, id=parent_id)

        CuentaPlantilla.objects.create(
            codigo=codigo,
            nombre=nombre,
            tipo=tipo,
            naturaleza=naturaleza,
            nivel=nivel,
            parent=parent,
            activa=activa,
        )
        return redirect("plan_maestro_lista")

    padres = CuentaPlantilla.objects.all().order_by("codigo")
    return render(request, "plan_cuentas/plan_maestro_form.html", {"padres": padres, "editando": False})


@login_required
def plan_maestro_editar(request, pk):
    if not _es_master(request.user):
        return redirect("home")

    cuenta = get_object_or_404(CuentaPlantilla, id=pk)

    if request.method == "POST":
        cuenta.codigo = (request.POST.get("codigo") or "").strip()
        cuenta.nombre = (request.POST.get("nombre") or "").strip()
        cuenta.tipo = (request.POST.get("tipo") or "").strip()
        cuenta.naturaleza = (request.POST.get("naturaleza") or "").strip()
        cuenta.nivel = int(request.POST.get("nivel") or 1)

        parent_id = request.POST.get("parent_id") or None
        if parent_id:
            cuenta.parent = get_object_or_404(CuentaPlantilla, id=parent_id)
        else:
            cuenta.parent = None

        cuenta.activa = request.POST.get("activa") == "on"
        cuenta.save()
        return redirect("plan_maestro_lista")

    padres = CuentaPlantilla.objects.exclude(id=cuenta.id).order_by("codigo")
    return render(
        request,
        "plan_cuentas/plan_maestro_form.html",
        {"cuenta": cuenta, "padres": padres, "editando": True},
    )


@login_required
def plan_maestro_eliminar(request, pk):
    if not _es_master(request.user):
        return redirect("home")

    cuenta = get_object_or_404(CuentaPlantilla, id=pk)

    if request.method == "POST":
        cuenta.delete()
        return redirect("plan_maestro_lista")

    return render(request, "plan_cuentas/plan_maestro_confirm_delete.html", {"cuenta": cuenta})
