import csv
from io import TextIOWrapper

from django.shortcuts import render
from django.contrib import messages

from .forms import CargaMasivaRutForm
from .models import RutMaestro


def carga_masiva_rut(request):

    if request.method == "POST":
        form = CargaMasivaRutForm(request.POST, request.FILES)

        if form.is_valid():

            archivo = form.cleaned_data["archivo"]
            file = TextIOWrapper(archivo.file, encoding="utf-8")

            # IMPORTANTE: separador ;
            reader = csv.reader(file, delimiter=";")

            creados = 0
            repetidos = 0

            for row in reader:

                if len(row) < 2:
                    continue

                rut = row[0].strip()
                nombre = row[1].strip()

                obj, created = RutMaestro.objects.get_or_create(
                    rut=rut,
                    defaults={"nombre": nombre}
                )

                if created:
                    creados += 1
                else:
                    repetidos += 1

            messages.success(
                request,
                f"Proceso terminado. Nuevos: {creados} | Repetidos: {repetidos}"
            )

    else:
        form = CargaMasivaRutForm()

    return render(request, "rut_cuentas/carga_masiva_rut.html", {"form": form})


def listado_rut(request):

    ruts = RutMaestro.objects.all().order_by("rut")

    return render(
        request,
        "rut_cuentas/listado_rut.html",
        {"ruts": ruts}
    )