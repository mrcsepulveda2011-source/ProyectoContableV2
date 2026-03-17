from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db.models import Sum


class PlanCuenta(models.Model):
    TIPO_AUXILIAR_CHOICES = [
        ('', 'Sin auxiliar'),
        ('proveedor', 'Proveedor'),
        ('cliente', 'Cliente'),
        ('tercero', 'Tercero'),
        ('credito', 'Crédito'),
        ('activo', 'Activo fijo'),
    ]

    empresa = models.ForeignKey('empresas.Empresa', on_delete=models.CASCADE)
    codigo = models.CharField(max_length=20)
    nombre = models.CharField(max_length=200)
    usa_auxiliar = models.BooleanField(default=False)
    tipo_auxiliar = models.CharField(max_length=20, choices=TIPO_AUXILIAR_CHOICES, blank=True)

    class Meta:
        unique_together = ('empresa', 'codigo')

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class Comprobante(models.Model):
    ESTADO_CHOICES = [
        ('borrador', 'Borrador'),
        ('confirmado', 'Confirmado'),
        ('anulado', 'Anulado'),
    ]

    empresa = models.ForeignKey('empresas.Empresa', on_delete=models.CASCADE)
    numero = models.PositiveIntegerField()
    fecha = models.DateField()
    glosa = models.CharField(max_length=300)
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='borrador')
    creado_por = models.ForeignKey(User, on_delete=models.PROTECT)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('empresa', 'numero')

    def __str__(self):
        return f"{self.empresa} #{self.numero} - {self.fecha}"

    def _totales_debe_haber(self):
        totales = self.lineas.aggregate(
            total_debe=Sum('debe'),
            total_haber=Sum('haber'),
        )
        total_debe = totales['total_debe'] or 0
        total_haber = totales['total_haber'] or 0
        return total_debe, total_haber

    def validar_para_confirmar(self):
        errores = {}

        lineas = self.lineas.all()
        cantidad = lineas.count()

        if cantidad < 2:
            errores['lineas'] = 'El comprobante debe tener al menos 2 líneas.'

        if lineas.filter(debe=0, haber=0).exists():
            errores['ceros'] = 'No puede haber líneas con Debe y Haber en cero.'

        if lineas.filter(debe__lt=0).exists() or lineas.filter(haber__lt=0).exists():
            errores['negativos'] = 'No se permiten valores negativos en Debe/Haber.'

        if lineas.exclude(debe=0).exclude(haber=0).exists():
            errores['doble'] = 'Una línea no puede tener Debe y Haber a la vez.'

        for ln in lineas:
            try:
                ln.clean()
            except ValidationError as e:
                errores[f'linea_{ln.id or "new"}'] = (
                    e.message_dict if hasattr(e, "message_dict") else e.messages
                )

        total_debe, total_haber = self._totales_debe_haber()
        if total_debe != total_haber:
            errores['cuadratura'] = (
                f'El comprobante no cuadra: Debe={total_debe} / Haber={total_haber}.'
            )

        if errores:
            raise ValidationError(errores)

    def confirmar(self):
        if self.estado != 'borrador':
            raise ValidationError({'estado': 'Solo se pueden confirmar comprobantes en estado borrador.'})

        self.validar_para_confirmar()
        self.estado = 'confirmado'
        self.save(update_fields=['estado'])


class ComprobanteLinea(models.Model):
    comprobante = models.ForeignKey(
        Comprobante,
        on_delete=models.CASCADE,
        related_name='lineas'
    )

    cuenta = models.ForeignKey(
        'plan_cuentas.CuentaEmpresa',
        on_delete=models.PROTECT
    )

    debe = models.IntegerField(default=0)
    haber = models.IntegerField(default=0)

    # 🔥 YA NO DEPENDE DE SII
    auxiliar_empresa = models.ForeignKey(
        'empresas.AuxiliarEmpresa',
        on_delete=models.PROTECT,
        blank=True,
        null=True,
        related_name='lineas_contables',
    )

    tipo_documento = models.ForeignKey(
        'empresas.TipoDocumentoEmpresa',
        on_delete=models.PROTECT,
        blank=True,
        null=True,
        related_name='lineas_contables',
    )

    numero_documento = models.CharField(max_length=30, blank=True, null=True)
    detalle = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"{self.cuenta} D:{self.debe} H:{self.haber}"

    def clean(self):
        errores = {}

        if (self.debe or 0) < 0 or (self.haber or 0) < 0:
            errores['monto'] = 'No se permiten valores negativos.'

        if (self.debe or 0) == 0 and (self.haber or 0) == 0:
            errores['monto'] = 'Debe o Haber debe ser distinto de cero.'

        if (self.debe or 0) > 0 and (self.haber or 0) > 0:
            errores['monto'] = 'Una línea no puede tener Debe y Haber a la vez.'

        empresa = None
        if self.comprobante_id:
            empresa = self.comprobante.empresa

        if empresa and self.auxiliar_empresa_id:
            if self.auxiliar_empresa.empresa_id != empresa.id:
                errores['auxiliar_empresa'] = (
                    'El auxiliar no pertenece a la empresa del comprobante.'
                )

        if empresa and self.tipo_documento_id:
            if self.tipo_documento.empresa_id != empresa.id:
                errores['tipo_documento'] = (
                    'El tipo de documento no pertenece a la empresa del comprobante.'
                )

        usa_auxiliar = bool(getattr(self.cuenta, 'usa_auxiliar', False))
        req_tipo = bool(getattr(self.cuenta, 'requiere_tipo_documento', False))
        req_num = bool(getattr(self.cuenta, 'requiere_numero_documento', False))

        if usa_auxiliar and not self.auxiliar_empresa_id:
            errores['auxiliar_empresa'] = 'Esta cuenta exige auxiliar.'

        if req_tipo and not self.tipo_documento_id:
            errores['tipo_documento'] = 'Esta cuenta exige tipo de documento.'

        if req_num and not (self.numero_documento or '').strip():
            errores['numero_documento'] = 'Esta cuenta exige número de documento.'

        if (self.numero_documento or '').strip() and not self.tipo_documento_id:
            errores['tipo_documento'] = (
                'Si hay número de documento, debes indicar tipo de documento.'
            )

        if errores:
            raise ValidationError(errores)


class Imputacion(models.Model):
    linea = models.ForeignKey(
        ComprobanteLinea,
        on_delete=models.CASCADE,
        related_name='imputaciones'
    )
    documento = models.ForeignKey(
        'documentos.Documento',
        on_delete=models.PROTECT
    )
    monto = models.IntegerField()

    def __str__(self):
        return f"{self.documento} -> {self.monto}"
class PlantillaContable(models.Model):

    nombre = models.CharField(max_length=100)

    tipo_documento = models.IntegerField()

    empresa = models.ForeignKey(
        "empresas.Empresa",
        on_delete=models.CASCADE
    )

    def __str__(self):
        return f"{self.nombre}"
class PlantillaContableLinea(models.Model):

    TIPO_DEBE = "DEBE"
    TIPO_HABER = "HABER"

    TIPO_CHOICES = [
        (TIPO_DEBE, "Debe"),
        (TIPO_HABER, "Haber"),
    ]

    plantilla = models.ForeignKey(
        PlantillaContable,
        on_delete=models.CASCADE,
        related_name="lineas"
    )

    tipo = models.CharField(
        max_length=10,
        choices=TIPO_CHOICES
    )

    cuenta = models.ForeignKey(
        "plan_cuentas.CuentaEmpresa",
        on_delete=models.PROTECT
    )

    campo_monto = models.CharField(
        max_length=50
    )

    orden = models.IntegerField()

    def __str__(self):
        return f"{self.plantilla.nombre} {self.tipo}"