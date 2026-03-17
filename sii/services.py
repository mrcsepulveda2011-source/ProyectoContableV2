import csv
import io

from django.db import transaction

from .models import ArchivoSII, CampoInterno, MapeoCampo, RegistroStaging


def _decode_csv_bytes(raw: bytes) -> str:
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("latin-1")


def _detect_delimiter(text: str) -> str:
    lines = text.splitlines()
    if not lines:
        return ","

    first_line = lines[0]
    semi = first_line.count(";")
    comma = first_line.count(",")
    tab = first_line.count("\t")
    pipe = first_line.count("|")

    # Heurística fuerte para ';' (Chile/Excel suele usarlo mucho)
    if semi >= 2 and semi >= comma and semi >= tab and semi >= pipe:
        return ";"
    if tab >= 2 and tab >= comma and tab >= pipe:
        return "\t"
    if pipe >= 2 and pipe >= comma:
        return "|"

    sample = text[:4096]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=[",", ";", "\t", "|"])
        return dialect.delimiter
    except Exception:
        return ","


def load_archivo_to_staging(archivo_id: int) -> dict:
    """
    Carga un ArchivoSII (en estado MAPEADO) a RegistroStaging, aplicando MapeoCampo.
    Reglas:
    - Solo app sii
    - No crea contabilidad
    - No infiere columnas
    - 'periodo' NO se mapea: se construye como YYYY-MM desde ArchivoSII.periodo_anio/mes
    """
    archivo = ArchivoSII.objects.get(pk=archivo_id)
    if archivo.estado == ArchivoSII.ESTADO_STAGING_CARGADO:
        raise ValueError("El archivo ya está cargado a staging (estado STAGING_CARGADO).")

    if archivo.estado != ArchivoSII.ESTADO_MAPEADO:
        raise ValueError("El archivo debe estar en estado MAPEADO para cargar staging.")

    mapeos = list(
        MapeoCampo.objects.filter(archivo=archivo).select_related("campo_interno")
    )

    mapped_columns = {
        m.campo_interno.nombre: (m.columna_csv or "").strip()
        for m in mapeos
        if (m.columna_csv or "").strip()
    }

    required_fields = set(
        CampoInterno.objects.filter(
            tipo_archivo=archivo.tipo,
            obligatorio=True,
        ).values_list("nombre", flat=True)
    )

    # 'periodo' se construye, no se mapea desde CSV
    required_fields.discard("periodo")

    missing_required_mappings = sorted(required_fields - set(mapped_columns.keys()))
    if missing_required_mappings:
        raise ValueError(
            "Faltan mapeos obligatorios: " + ", ".join(missing_required_mappings)
        )

    with archivo.archivo.open("rb") as f:
        raw = f.read()

    text = _decode_csv_bytes(raw)
    if not text.strip():
        raise ValueError("El archivo CSV está vacío.")

    delimiter = _detect_delimiter(text)
    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)

    fieldnames = reader.fieldnames or []
    header_map = {h.strip(): h for h in fieldnames if isinstance(h, str) and h.strip()}
    if not header_map:
        raise ValueError("No se detectaron encabezados en el CSV.")

    missing_headers = sorted(set(mapped_columns.values()) - set(header_map.keys()))
    if missing_headers:
        raise ValueError(
            "Hay columnas mapeadas que no existen en el CSV: " + ", ".join(missing_headers)
        )

    summary = {"total": 0, "ok": 0, "warn": 0, "error": 0}

    with transaction.atomic():
        RegistroStaging.objects.filter(archivo=archivo).delete()

        for row_number, row in enumerate(reader, start=1):
            raw_data = {
                (k.strip() if isinstance(k, str) else k): (
                    v.strip() if isinstance(v, str) else ("" if v is None else v)
                )
                for k, v in row.items()
            }

            normalized_data = {}
            errors: list[str] = []

            for internal_name, mapped_header in mapped_columns.items():
                original_header = header_map[mapped_header]
                value = row.get(original_header)
                normalized_data[internal_name] = (
                    value.strip() if isinstance(value, str) else ""
                )

            # Construir periodo desde el ArchivoSII (dato externo al CSV)
            try:
                anio = int(archivo.periodo_anio)
                mes = int(archivo.periodo_mes)
                if mes < 1 or mes > 12:
                    raise ValueError
                normalized_data["periodo"] = f"{anio}-{mes:02d}"
            except (TypeError, ValueError):
                errors.append("Conversión crítica fallida al construir periodo.")

            # Validar obligatorios por fila (excluye periodo porque se construye arriba)
            for field_name in required_fields:
                value = normalized_data.get(field_name)
                if value is None or (isinstance(value, str) and value.strip() == ""):
                    errors.append(f"Campo obligatorio faltante: {field_name}")

            status = RegistroStaging.STATUS_ERROR if errors else RegistroStaging.STATUS_OK
            summary["error" if errors else "ok"] += 1

            RegistroStaging.objects.create(
                archivo=archivo,
                row_number=row_number,
                raw_data=raw_data,
                normalized_data=normalized_data,
                errors=errors,
                status=status,
            )
            summary["total"] += 1

    # Actualizar estado si no hubo errores
    if summary["error"] == 0:
        archivo.estado = ArchivoSII.ESTADO_STAGING_CARGADO
        archivo.save(update_fields=["estado"])
    return summary