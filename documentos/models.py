from django.db import models
from empresas.models import Empresa


class Documento(models.Model):
    empresa = models.ForeignKey(
        Empresa,
        on_delete=models.CASCADE
    )

    rut = models.CharField(
        max_length=12
    )

    tipo = models.CharField(
        max_length=30
    )

    folio = models.CharField(
        max_length=50
    )

    fecha = models.DateField()

    neto = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0
    )

    iva = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0
    )

    total = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )

    saldo = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )

    def __str__(self):
        return f"{self.tipo} {self.folio}"