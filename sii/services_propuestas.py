from sii.models import (
    ArchivoSII,
    RegistroStaging,
    PropuestaContable,
    ConfiguracionContableSIIEmpresa,
    ReglaContableAuxiliar,
    ProveedorMaestro,
    ReglaContableMaestra,
)

from empresas.models import AuxiliarEmpresa
from plan_cuentas.models import CuentaEmpresa


def _normalizar_rut(rut):
    return (rut or "").strip().upper()


def _obtener_regla_local(empresa, auxiliar):
    return ReglaContableAuxiliar.objects.filter(
        empresa=empresa,
        auxiliar=auxiliar,
        activa=True,
    ).select_related(
        "cuenta_neto_compra",
        "cuenta_neto_venta",
    ).first()


def _obtener_regla_maestra_por_rut(rut):
    proveedor = ProveedorMaestro.objects.filter(
        rut=_normalizar_rut(rut),
        activa=True,
    ).first()

    if not proveedor:
        return None

    return ReglaContableMaestra.objects.filter(
        proveedor=proveedor,
        activa=True,
    ).first()


def _buscar_cuenta_empresa_por_codigo(empresa, codigo):
    codigo = (codigo or "").strip()
    if not codigo:
        return None

    return CuentaEmpresa.objects.filter(
        empresa=empresa,
        codigo=codigo,
    ).first()


def _resolver_cuenta_neto(archivo, auxiliar, rut):
    empresa = archivo.empresa

    regla_local = _obtener_regla_local(empresa, auxiliar)
    if regla_local:
        if archivo.tipo == ArchivoSII.TIPO_COMPRA and regla_local.cuenta_neto_compra:
            return regla_local.cuenta_neto_compra

        if archivo.tipo == ArchivoSII.TIPO_VENTA and regla_local.cuenta_neto_venta:
            return regla_local.cuenta_neto_venta

    regla_maestra = _obtener_regla_maestra_por_rut(rut)
    if regla_maestra:
        if archivo.tipo == ArchivoSII.TIPO_COMPRA:
            return _buscar_cuenta_empresa_por_codigo(
                empresa,
                regla_maestra.codigo_cuenta_neto_compra,
            )

        if archivo.tipo == ArchivoSII.TIPO_VENTA:
            return _buscar_cuenta_empresa_por_codigo(
                empresa,
                regla_maestra.codigo_cuenta_neto_venta,
            )

    return None


def generar_propuestas_desde_archivo(archivo):
    config = ConfiguracionContableSIIEmpresa.objects.get(
        empresa=archivo.empresa
    )

    registros = RegistroStaging.objects.filter(
        archivo=archivo,
        status="OK"
    )

    creadas = 0
    omitidas_sin_regla = 0
    omitidas_duplicadas = 0

    for r in registros:

        if PropuestaContable.objects.filter(registro_staging=r).exists():
            omitidas_duplicadas += 1
            continue

        data = r.normalized_data

        rut = _normalizar_rut(data.get("rut_contraparte"))
        folio = (data.get("folio") or "").strip()

        auxiliar = None

        if rut:
            auxiliar, _ = AuxiliarEmpresa.objects.get_or_create(
                empresa=archivo.empresa,
                rut=rut,
                defaults={
                    "razon_social": rut
                }
            )

        cuenta_neto = _resolver_cuenta_neto(archivo, auxiliar, rut)

        if not cuenta_neto:
            omitidas_sin_regla += 1
            continue

        if archivo.tipo == ArchivoSII.TIPO_COMPRA:
            cuenta_iva = config.cuenta_iva_credito
            cuenta_total = config.cuenta_proveedores
        else:
            cuenta_iva = config.cuenta_iva_debito
            cuenta_total = config.cuenta_clientes

        PropuestaContable.objects.create(
            registro_staging=r,
            auxiliar_empresa=auxiliar,
            cuenta_neto=cuenta_neto,
            cuenta_iva=cuenta_iva,
            cuenta_total=cuenta_total,
            numero_documento=folio,
            detalle=f"SII {archivo.tipo} DOC {data.get('tipo_doc')}",
        )

        creadas += 1

    return {
        "creadas": creadas,
        "omitidas_sin_regla": omitidas_sin_regla,
        "omitidas_duplicadas": omitidas_duplicadas,
    }