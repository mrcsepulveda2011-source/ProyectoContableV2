from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models.deletion import ProtectedError
from django.db import transaction

from .models import Empresa
from .forms import EmpresaForm

from contabilidad.models import Comprobante, ComprobanteLinea
from plan_cuentas.models import CuentaEmpresa  # SI TU MODELO SE LLAMA PlanCuenta, CAMBIA AQUÍ


def _es_master(user):
    return hasattr(user, "perfil") and user.perfil.rol == "MASTER"


@login_required
def home(request):
    if _es_master(request.user):
        empresas = Empresa.objects.all().order_by('razon_social')
        return render(request, "empresas/home.html", {"empresas": empresas})

    return redirect('menu_reportes')


@login_required
def empresa_crear(request):
    if not _es_master(request.user):
        return redirect('home')

    form = EmpresaForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect('home')

    return render(request, "empresas/empresa_form.html", {"form": form})


@login_required
def empresa_editar(request, empresa_id):
    if not _es_master(request.user):
        return redirect('home')

    empresa = get_object_or_404(Empresa, id=empresa_id)
    form = EmpresaForm(request.POST or None, instance=empresa)

    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect('home')

    return render(request, "empresas/empresa_form.html", {"form": form})


@login_required
def empresa_eliminar(request, empresa_id):
    if not _es_master(request.user):
        return redirect('home')

    empresa = get_object_or_404(Empresa, id=empresa_id)

    if request.method == "POST":
        try:
            empresa.delete()
            messages.success(request, "Empresa eliminada.")
            return redirect('home')

        except ProtectedError:
            messages.error(
                request,
                "No se puede eliminar: la empresa tiene datos asociados."
            )

    return render(
        request,
        "empresas/empresa_confirm_delete.html",
        {"empresa": empresa}
    )


@login_required
def empresa_eliminar_con_todo(request, empresa_id):
    if not _es_master(request.user):
        return redirect('home')

    empresa = get_object_or_404(Empresa, id=empresa_id)

    if request.method == "POST":
        with transaction.atomic():
            ComprobanteLinea.objects.filter(
                comprobante__empresa=empresa
            ).delete()

            Comprobante.objects.filter(
                empresa=empresa
            ).delete()

            CuentaEmpresa.objects.filter(
                empresa=empresa
            ).delete()

            empresa.delete()

        messages.success(request, "Empresa de prueba eliminada con todo.")
        return redirect('home')

    return redirect('home')


@login_required
def empresa_entrar(request, empresa_id):
    if not _es_master(request.user):
        return redirect('home')

    request.session['empresa_activa_id'] = empresa_id
    return redirect('empresa_menu')


def _empresa_activa_id(request):
    return request.session.get('empresa_activa_id')


@login_required
def empresa_menu(request):
    empresa_id = _empresa_activa_id(request)
    if not empresa_id:
        return redirect('home')

    empresa = get_object_or_404(Empresa, id=empresa_id)
    return render(request, "empresas/menu.html", {"empresa": empresa})


@login_required
def empresa_salir(request):
    request.session.pop('empresa_activa_id', None)
    return redirect('home')
