from django.db import models
from django.core.exceptions import ValidationError


class NaturalezaSaldo(models.TextChoices):
    DEUDORA = "DEUDORA", "Deudora"
    ACREEDORA = "ACREEDORA", "Acreedora"


class TipoCuenta(models.TextChoices):
    ACTIVO = "ACTIVO", "Activo"
    PASIVO = "PASIVO", "Pasivo"
    PATRIMONIO = "PATRIMONIO", "Patrimonio"
    INGRESO = "INGRESO", "Ingreso"
    GASTO = "GASTO", "Gasto"
    ORDEN = "ORDEN", "Orden"


class CuentaPlantilla(models.Model):
    codigo = models.CharField(max_length=30, unique=True)
    nombre = models.CharField(max_length=200)

    tipo = models.CharField(max_length=20, choices=TipoCuenta.choices)
    naturaleza = models.CharField(max_length=20, choices=NaturalezaSaldo.choices)

    nivel = models.PositiveSmallIntegerField(default=1)
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="hijos",
    )

    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Cuenta plantilla"
        verbose_name_plural = "Cuentas plantilla"
        ordering = ["codigo"]

    def clean(self):
        super().clean()
        if self.parent_id and self.parent_id == self.id:
            raise ValidationError("Una cuenta no puede ser padre de sí misma.")
        if self.parent and self.nivel <= self.parent.nivel:
            raise ValidationError("El nivel debe ser mayor que el nivel del padre.")

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class CuentaEmpresa(models.Model):
    empresa = models.ForeignKey(
        "empresas.Empresa",
        on_delete=models.CASCADE,
        related_name="cuentas",
    )

    codigo = models.CharField(max_length=30)
    nombre = models.CharField(max_length=200)

    tipo = models.CharField(max_length=20, choices=TipoCuenta.choices)
    naturaleza = models.CharField(max_length=20, choices=NaturalezaSaldo.choices)

    nivel = models.PositiveSmallIntegerField(default=1)
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="hijos",
    )

    activa = models.BooleanField(default=True)

    usa_auxiliar = models.BooleanField(default=False)
    requiere_tipo_documento = models.BooleanField(default=False)
    requiere_numero_documento = models.BooleanField(default=False)

    origen_plantilla = models.ForeignKey(
        CuentaPlantilla,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="clones",
    )

    class Meta:
        verbose_name = "Cuenta empresa"
        verbose_name_plural = "Cuentas empresa"
        ordering = ["empresa_id", "codigo"]
        constraints = [
            models.UniqueConstraint(
                fields=["empresa", "codigo"],
                name="uq_cuentaempresa_empresa_codigo",
            )
        ]

    @property
    def es_hoja(self):
        return not self.hijos.exists()

    def clean(self):
        super().clean()

        if self.parent_id and self.parent_id == self.id:
            raise ValidationError("Una cuenta no puede ser padre de sí misma.")

        if self.parent:
            if self.parent.empresa_id != self.empresa_id:
                raise ValidationError("El padre debe pertenecer a la misma empresa.")
            if self.nivel <= self.parent.nivel:
                raise ValidationError("El nivel debe ser mayor que el nivel del padre.")

        if self.requiere_numero_documento and not self.requiere_tipo_documento:
            raise ValidationError(
                "Si requiere número de documento, también debe requerir tipo de documento."
            )

    def __str__(self):
        return f"[{self.empresa_id}] {self.codigo} - {self.nombre}"