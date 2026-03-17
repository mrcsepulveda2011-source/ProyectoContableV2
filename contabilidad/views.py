from io import BytesIO

from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Max
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

from plan_cuentas.models import CuentaEmpresa
from .empresa_activa import empresa_activa_required, get_empresa_activa
from .models import Comprobante
from .forms import ComprobanteForm, ComprobanteLineaFormSet


@login_required
@empresa_activa_required
def comprobantes_lista(request):
    empresa = get_empresa_activa(request)
    qs = Comprobante.objects.filter(empresa=empresa).order_by("-fecha", "-numero")[:200]
    return render(request, "contabilidad/comprobantes_lista.html", {"empresa": empresa, "comprobantes": qs})


@login_required
@empresa_activa_required
def comprobantes_nuevo(request):
    empresa = get_empresa_activa(request)

    if request.method == "POST":
        form = ComprobanteForm(request.POST)
        formset = ComprobanteLineaFormSet(request.POST, empresa=empresa)  # ✅ AQUÍ

        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                ultimo = Comprobante.objects.filter(empresa=empresa).aggregate(m=Max("numero"))["m"] or 0

                comprobante = form.save(commit=False)
                comprobante.empresa = empresa
                comprobante.numero = ultimo + 1
                comprobante.creado_por = request.user
                comprobante.estado = "borrador"
                comprobante.save()

                formset.instance = comprobante
                formset.save()

            return redirect("comprobantes_editar", comprobante_id=comprobante.id)
    else:
        form = ComprobanteForm()
        formset = ComprobanteLineaFormSet(empresa=empresa)  # ✅ AQUÍ

    return render(
        request,
        "contabilidad/comprobantes_form.html",
        {"empresa": empresa, "form": form, "formset": formset, "editando": False},
    )


@login_required
@empresa_activa_required
def comprobantes_editar(request, comprobante_id):
    empresa = get_empresa_activa(request)
    comprobante = get_object_or_404(Comprobante, id=comprobante_id, empresa=empresa)

    if request.method == "POST":
        form = ComprobanteForm(request.POST, instance=comprobante)
        formset = ComprobanteLineaFormSet(request.POST, instance=comprobante, empresa=empresa)  # ✅ AQUÍ

        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                form.save()
                formset.save()
            return redirect("comprobantes_editar", comprobante_id=comprobante.id)
    else:
        form = ComprobanteForm(instance=comprobante)
        formset = ComprobanteLineaFormSet(instance=comprobante, empresa=empresa)  # ✅ AQUÍ

    return render(
        request,
        "contabilidad/comprobantes_form.html",
        {"empresa": empresa, "form": form, "formset": formset, "editando": True, "comprobante": comprobante},
    )


@login_required
@empresa_activa_required
def comprobantes_confirmar(request, comprobante_id):
    empresa = get_empresa_activa(request)
    comprobante = get_object_or_404(Comprobante, id=comprobante_id, empresa=empresa)

    if request.method != "POST":
        return HttpResponse("Método no permitido.", status=405)

    try:
        comprobante.confirmar()
        messages.success(request, "Comprobante confirmado ✅")
    except ValidationError as e:
        if hasattr(e, "message_dict"):
            for _, msg in e.message_dict.items():
                if isinstance(msg, (list, tuple)):
                    for m in msg:
                        messages.error(request, m)
                else:
                    messages.error(request, msg)
        else:
            messages.error(request, str(e))

        return redirect("comprobantes_editar", comprobante_id=comprobante.id)

    return redirect("comprobantes_lista")


@login_required
@empresa_activa_required
def comprobantes_volver_borrador(request, comprobante_id):
    empresa = get_empresa_activa(request)
    comprobante = get_object_or_404(Comprobante, id=comprobante_id, empresa=empresa)

    if request.method != "POST":
        return HttpResponse("Método no permitido.", status=405)

    comprobante.estado = "borrador"
    comprobante.save(update_fields=["estado"])
    return redirect("comprobantes_lista")


@login_required
@empresa_activa_required
def comprobantes_eliminar(request, comprobante_id):
    empresa = get_empresa_activa(request)
    comprobante = get_object_or_404(Comprobante, id=comprobante_id, empresa=empresa)

    if request.method == "POST":
        comprobante.delete()
        return redirect("comprobantes_lista")

    return render(
        request,
        "contabilidad/comprobantes_confirm_delete.html",
        {"empresa": empresa, "comprobante": comprobante},
    )


@login_required
@empresa_activa_required
def comprobantes_imprimir(request, comprobante_id):
    empresa = get_empresa_activa(request)
    comprobante = get_object_or_404(
        Comprobante.objects.prefetch_related("lineas__cuenta"),
        id=comprobante_id,
        empresa=empresa,
    )

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    y = height - 40
    p.setFont("Helvetica-Bold", 14)
    p.drawString(40, y, f"Comprobante #{comprobante.numero} - {comprobante.fecha}")
    y -= 18

    p.setFont("Helvetica", 10)
    p.drawString(40, y, f"Empresa: {empresa.razon_social} ({empresa.rut})")
    y -= 14
    p.drawString(40, y, f"Estado: {comprobante.estado} | Creado por: {comprobante.creado_por}")
    y -= 14
    p.drawString(40, y, f"Glosa: {comprobante.glosa}")
    y -= 22

    p.setFont("Helvetica-Bold", 10)
    p.drawString(40, y, "Cuenta")
    p.drawString(260, y, "Detalle")
    p.drawRightString(470, y, "Debe")
    p.drawRightString(540, y, "Haber")
    y -= 12
    p.line(40, y, 555, y)
    y -= 14

    total_debe = 0
    total_haber = 0

    p.setFont("Helvetica", 9)
    for linea in comprobante.lineas.all():
        if y < 80:
            p.showPage()
            y = height - 50
            p.setFont("Helvetica", 9)

        cuenta_txt = f"{linea.cuenta.codigo} {linea.cuenta.nombre}"
        if linea.rut_auxiliar:
            cuenta_txt += f" (Aux: {linea.rut_auxiliar})"

        p.drawString(40, y, cuenta_txt[:38])
        p.drawString(260, y, (linea.detalle or "")[:40])

        debe = linea.debe or 0
        haber = linea.haber or 0
        total_debe += debe
        total_haber += haber

        p.drawRightString(470, y, f"{debe:,}")
        p.drawRightString(540, y, f"{haber:,}")
        y -= 14

    y -= 6
    p.line(40, y, 555, y)
    y -= 16

    p.setFont("Helvetica-Bold", 10)
    p.drawRightString(470, y, f"{total_debe:,}")
    p.drawRightString(540, y, f"{total_haber:,}")

    y -= 18
    p.setFont("Helvetica", 10)
    estado_cuadre = "CUADRA" if total_debe == total_haber else "NO CUADRA"
    p.drawString(40, y, f"Resultado: {estado_cuadre}")

    p.showPage()
    p.save()

    pdf = buffer.getvalue()
    buffer.close()

    filename = f"comprobante_{empresa.rut}_{comprobante.numero}.pdf"
    resp = HttpResponse(pdf, content_type="application/pdf")
    resp["Content-Disposition"] = f'inline; filename="{filename}"'
    return resp


@login_required
@empresa_activa_required
def plancuentas_lista(request):
    empresa = get_empresa_activa(request)
    cuentas = CuentaEmpresa.objects.filter(empresa=empresa, activa=True).order_by("codigo")
    return render(
        request,
        "contabilidad/plancuentas_lista.html",
        {"empresa": empresa, "cuentas": cuentas},
    )
