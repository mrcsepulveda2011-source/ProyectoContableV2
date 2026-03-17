from django.db import models
from empresas.models import Empresa
from plan_cuentas.models import CuentaEmpresa


class ArchivoSII(models.Model):

    TIPO_COMPRA = "COMPRA"
    TIPO_VENTA = "VENTA"

    TIPO_CHOICES = [
        (TIPO_COMPRA, "Compra"),
        (TIPO_VENTA, "Venta"),
    ]

    ESTADO_SUBIDO = "SUBIDO"
    ESTADO_MAPEADO = "MAPEADO"

    ESTADO_CHOICES = [
        (ESTADO_SUBIDO, "Subido"),
        (ESTADO_MAPEADO, "Mapeado"),
    ]

    empresa = models.ForeignKey(
        Empresa,
        on_delete=models.CASCADE,
        related_name="archivos_sii"
    )

    nombre_archivo = models.CharField(max_length=255)

    tipo = models.CharField(
        max_length=10,
        choices=TIPO_CHOICES
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default=ESTADO_SUBIDO
    )

    fecha_subida = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre_archivo} ({self.tipo})"


class RutCuentaMap(models.Model):

    empresa = models.ForeignKey(
        Empresa,
        on_delete=models.CASCADE,
        related_name="rut_cuentas"
    )

    rut = models.CharField(max_length=20)

    nombre = models.CharField(max_length=255)

    cuenta_contable = models.ForeignKey(
        CuentaEmpresa,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ruts_mapeados"
    )

    activo = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("empresa", "rut")
        ordering = ["rut"]

    def __str__(self):
        return f"{self.rut} - {self.nombre}"