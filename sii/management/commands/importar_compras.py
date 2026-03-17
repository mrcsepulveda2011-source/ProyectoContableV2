import csv
from django.core.management.base import BaseCommand
from rut_cuentas.models import RutMaestro


class Command(BaseCommand):
    help = "Importa compras desde RCV y crea RUT maestros si no existen"

    def add_arguments(self, parser):
        parser.add_argument("archivo", type=str)

    def handle(self, *args, **options):

        archivo = options["archivo"]

        creados = 0
        existentes = 0

        with open(archivo, newline="", encoding="latin1") as f:
            reader = csv.DictReader(f, delimiter=";")

            for fila in reader:

                rut = (fila.get("RUT Proveedor") or "").strip()
                nombre = (fila.get("Razon Social") or "").strip()

                if not rut:
                    continue

                obj, creado = RutMaestro.objects.get_or_create(
                    rut=rut,
                    defaults={"nombre": nombre}
                )

                if creado:
                    creados += 1
                    self.stdout.write(f"CREADO {rut} {nombre}")
                else:
                    existentes += 1

        self.stdout.write("-----")
        self.stdout.write(f"Creados: {creados}")
        self.stdout.write(f"Existentes: {existentes}")