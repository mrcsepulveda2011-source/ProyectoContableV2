from django.core.management.base import BaseCommand
from django.db import transaction

from plan_cuentas.models import CuentaPlantilla, TipoCuenta, NaturalezaSaldo


class Command(BaseCommand):
    help = "Carga (o actualiza) un plan de cuentas plantilla base en CuentaPlantilla."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Elimina todas las cuentas plantilla antes de cargar.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        reset = options["reset"]

        if reset:
            CuentaPlantilla.objects.all().delete()
            self.stdout.write(self.style.WARNING("Plantilla eliminada (reset)."))

        # Plan base mínimo (editable). Estructura simple con jerarquía por parent_codigo.
        data = [
            # Activo
            {"codigo": "1", "nombre": "ACTIVO", "tipo": TipoCuenta.ACTIVO, "naturaleza": NaturalezaSaldo.DEUDORA, "nivel": 1, "parent_codigo": None},
            {"codigo": "11", "nombre": "ACTIVO CIRCULANTE", "tipo": TipoCuenta.ACTIVO, "naturaleza": NaturalezaSaldo.DEUDORA, "nivel": 2, "parent_codigo": "1"},
            {"codigo": "1101", "nombre": "CAJA", "tipo": TipoCuenta.ACTIVO, "naturaleza": NaturalezaSaldo.DEUDORA, "nivel": 3, "parent_codigo": "11"},
            {"codigo": "1102", "nombre": "BANCO", "tipo": TipoCuenta.ACTIVO, "naturaleza": NaturalezaSaldo.DEUDORA, "nivel": 3, "parent_codigo": "11"},

            # Pasivo
            {"codigo": "2", "nombre": "PASIVO", "tipo": TipoCuenta.PASIVO, "naturaleza": NaturalezaSaldo.ACREEDORA, "nivel": 1, "parent_codigo": None},
            {"codigo": "21", "nombre": "PASIVO CIRCULANTE", "tipo": TipoCuenta.PASIVO, "naturaleza": NaturalezaSaldo.ACREEDORA, "nivel": 2, "parent_codigo": "2"},
            {"codigo": "2101", "nombre": "PROVEEDORES", "tipo": TipoCuenta.PASIVO, "naturaleza": NaturalezaSaldo.ACREEDORA, "nivel": 3, "parent_codigo": "21"},

            # Patrimonio
            {"codigo": "3", "nombre": "PATRIMONIO", "tipo": TipoCuenta.PATRIMONIO, "naturaleza": NaturalezaSaldo.ACREEDORA, "nivel": 1, "parent_codigo": None},
            {"codigo": "31", "nombre": "CAPITAL", "tipo": TipoCuenta.PATRIMONIO, "naturaleza": NaturalezaSaldo.ACREEDORA, "nivel": 2, "parent_codigo": "3"},

            # Ingresos
            {"codigo": "4", "nombre": "INGRESOS", "tipo": TipoCuenta.INGRESO, "naturaleza": NaturalezaSaldo.ACREEDORA, "nivel": 1, "parent_codigo": None},
            {"codigo": "41", "nombre": "VENTAS", "tipo": TipoCuenta.INGRESO, "naturaleza": NaturalezaSaldo.ACREEDORA, "nivel": 2, "parent_codigo": "4"},

            # Gastos
            {"codigo": "5", "nombre": "GASTOS", "tipo": TipoCuenta.GASTO, "naturaleza": NaturalezaSaldo.DEUDORA, "nivel": 1, "parent_codigo": None},
            {"codigo": "51", "nombre": "COSTOS Y GASTOS", "tipo": TipoCuenta.GASTO, "naturaleza": NaturalezaSaldo.DEUDORA, "nivel": 2, "parent_codigo": "5"},
        ]

        # 1) Crear/actualizar sin parent primero
        creadas = 0
        actualizadas = 0
        mapa = {}  # codigo -> CuentaPlantilla

        for item in data:
            obj, created = CuentaPlantilla.objects.update_or_create(
                codigo=item["codigo"],
                defaults={
                    "nombre": item["nombre"],
                    "tipo": item["tipo"],
                    "naturaleza": item["naturaleza"],
                    "nivel": item["nivel"],
                    "activa": True,
                    "parent": None,
                },
            )
            mapa[obj.codigo] = obj
            creadas += 1 if created else 0
            actualizadas += 0 if created else 1

        # 2) Setear parents
        for item in data:
            parent_codigo = item["parent_codigo"]
            if not parent_codigo:
                continue
            hijo = mapa[item["codigo"]]
            padre = mapa.get(parent_codigo)
            if padre and hijo.parent_id != padre.id:
                hijo.parent = padre
                hijo.save(update_fields=["parent"])

        self.stdout.write(self.style.SUCCESS(f"Plantilla lista. Creadas: {creadas}, Actualizadas: {actualizadas}"))
