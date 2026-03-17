from contabilidad.models import Comprobante, ComprobanteLinea
from sii.models import PropuestaContable
from django.contrib.auth.models import User
from django.db import transaction
from datetime import datetime


def contabilizar_propuesta(propuesta_id, usuario_id):

    propuesta = PropuestaContable.objects.select_related(
        "registro_staging",
        "registro_staging__archivo",
        "cuenta_neto",
        "cuenta_iva",
        "cuenta_total",
        "auxiliar_empresa",
    ).get(id=propuesta_id)

    empresa = propuesta.registro_staging.archivo.empresa
    data = propuesta.registro_staging.normalized_data

    monto_neto = int(data.get("monto_neto") or 0)
    monto_iva = int(data.get("monto_iva") or 0)
    monto_total = int(data.get("monto_total") or 0)

    fecha = datetime.strptime(data.get("fecha_doc"), "%d/%m/%Y").date()

    usuario = User.objects.get(id=usuario_id)

    with transaction.atomic():

        numero = (
            Comprobante.objects.filter(empresa=empresa).count() + 1
        )

        comprobante = Comprobante.objects.create(
            empresa=empresa,
            numero=numero,
            fecha=fecha,
            glosa=f"SII DOC {data.get('tipo_doc')} FOLIO {data.get('folio')}",
            creado_por=usuario,
        )

        if monto_neto > 0:
            ComprobanteLinea.objects.create(
                comprobante=comprobante,
                cuenta=propuesta.cuenta_neto,
                debe=monto_neto,
                auxiliar_empresa=propuesta.auxiliar_empresa,
                numero_documento=propuesta.numero_documento,
            )

        if monto_iva > 0:
            ComprobanteLinea.objects.create(
                comprobante=comprobante,
                cuenta=propuesta.cuenta_iva,
                debe=monto_iva,
                auxiliar_empresa=propuesta.auxiliar_empresa,
                numero_documento=propuesta.numero_documento,
            )

        ComprobanteLinea.objects.create(
            comprobante=comprobante,
            cuenta=propuesta.cuenta_total,
            haber=monto_total,
            auxiliar_empresa=propuesta.auxiliar_empresa,
            numero_documento=propuesta.numero_documento,
        )

        propuesta.estado_revision = "contabilizado"
        propuesta.save()

    return comprobante.id