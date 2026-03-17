from django.core.exceptions import ValidationError
from django.db import models
from plan_cuentas.models import CuentaPlantilla
from .validators import validar_rut


class RutMaestro(models.Model):
    rut = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=255)

    cuenta_contable = models.ForeignKey(
        CuentaPlantilla,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ruts_maestros"
    )

    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ["rut"]

    def clean(self):
        if not validar_rut(self.rut):
            raise ValidationError({"rut": "El RUT ingresado no es válido."})

    def __str__(self):
        return f"{self.rut} - {self.nombre}"