import csv
from io import TextIOWrapper

from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from empresas.models import Empresa
from .models import RutCuentaMap
from .forms import RutCuentaMapForm, CargaMasivaRutForm


def _get_empresa_demo():
    return Empresa.objects.first()


def inicio_rut_cuentas(request):
    return render(request, "sii/inicio_rut_cuentas.html")


def carga_masiva_rut(request):
    empresa = _get_empresa_demo()

    if empresa is None:
        messages.error(request, "No existe ninguna empresa creada.")
        return redirect("sii:inicio_rut_cuentas")

    if request.method == "POST":
        form = CargaMasivaRutForm(request.POST, request.FILES)
        if form.is_valid():
            archivo = form.cleaned_data["archivo"]
            creados = 0
            repetidos = 0

            try:
                decoded_file = TextIOWrapper(archivo.file, encoding="utf-8")
                reader = csv.reader(decoded_file)

                for row in reader:
                    if len(row) < 2:
                        continue

                    rut = str(row[0]).strip()
                    nombre = str(row[1]).strip()

                    if not rut:
                        continue

                    obj, created = RutCuentaMap.objects.get_or_create(
                        empresa=empresa,
                        rut=rut,
                        defaults={"nombre": nombre}
                    )

                    if created:
                        creados += 1
                    else:
                        repetidos += 1
                        if nombre and obj.nombre != nombre:
                            obj.nombre = nombre
                            obj.save()

                messages.success(
                    request,
                    f"Carga finalizada. Nuevos: {creados} | Repetidos: {repetidos}"
                )
                return redirect("sii:listado_rut_cuentas")

            except Exception as e:
                messages.error(request, f"Error al procesar archivo: {e}")
    else:
        form = CargaMasivaRutForm()

    return render(request, "sii/carga_masiva_rut.html", {"form": form})


def listado_rut_cuentas(request):
    empresa = _get_empresa_demo()

    if empresa is None:
        registros = []
    else:
        registros = RutCuentaMap.objects.filter(empresa=empresa).select_related("cuenta_contable")

    return render(
        request,
        "sii/listado_rut_cuentas.html",
        {"registros": registros}
    )


def editar_rut_cuenta(request, pk):
    empresa = _get_empresa_demo()

    if empresa is None:
        messages.error(request, "No existe ninguna empresa creada.")
        return redirect("sii:inicio_rut_cuentas")

    registro = get_object_or_404(RutCuentaMap, pk=pk, empresa=empresa)

    if request.method == "POST":
        form = RutCuentaMapForm(request.POST, instance=registro, empresa=empresa)
        if form.is_valid():
            form.save()
            messages.success(request, "Registro actualizado correctamente.")
            return redirect("sii:listado_rut_cuentas")
    else:
        form = RutCuentaMapForm(instance=registro, empresa=empresa)

    return render(
        request,
        "sii/editar_rut_cuenta.html",
        {"form": form, "registro": registro}
    )