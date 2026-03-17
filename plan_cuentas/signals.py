from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from empresas.models import Empresa
from .models import CuentaPlantilla, CuentaEmpresa


def clonar_plan_a_empresa(empresa: Empresa) -> None:
    # Si ya tiene plan, no clonar
    if CuentaEmpresa.objects.filter(empresa=empresa).exists():
        return

    plantillas = list(
        CuentaPlantilla.objects.all().order_by("nivel", "codigo")
    )

    if not plantillas:
        return

    # 1) Crear todas las cuentas sin parent
    with transaction.atomic():
        mapa = {}  # plantilla_id -> CuentaEmpresa

        for p in plantillas:
            ce = CuentaEmpresa.objects.create(
                empresa=empresa,
                codigo=p.codigo,
                nombre=p.nombre,
                tipo=p.tipo,
                naturaleza=p.naturaleza,
                nivel=p.nivel,
                parent=None,
                activa=p.activa,
                origen_plantilla=p,
            )
            mapa[p.id] = ce

        # 2) Asignar parent en segunda pasada
        for p in plantillas:
            if not p.parent_id:
                continue
            hijo = mapa.get(p.id)
            padre = mapa.get(p.parent_id)
            if hijo and padre:
                hijo.parent = padre
                hijo.save(update_fields=["parent"])


@receiver(post_save, sender=Empresa)
def crear_plan_cuentas_al_crear_empresa(sender, instance: Empresa, created: bool, **kwargs):
    if not created:
        return
    clonar_plan_a_empresa(instance)


@receiver(post_save, sender=CuentaPlantilla)
def crear_cuenta_plantilla_en_empresas_existentes(sender, instance, created, **kwargs):
    if not created:
        return

    empresas = Empresa.objects.all()

    for empresa in empresas:
        parent_empresa = None

        if instance.parent_id:
            parent_empresa = CuentaEmpresa.objects.filter(
                empresa=empresa,
                origen_plantilla=instance.parent
            ).first()

        CuentaEmpresa.objects.get_or_create(
            empresa=empresa,
            codigo=instance.codigo,
            defaults={
                "nombre": instance.nombre,
                "tipo": instance.tipo,
                "naturaleza": instance.naturaleza,
                "nivel": instance.nivel,
                "parent": parent_empresa,
                "activa": instance.activa,
                "usa_auxiliar": False,
                "requiere_tipo_documento": False,
                "requiere_numero_documento": False,
                "origen_plantilla": instance,
            }
        )