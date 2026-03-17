from django.db import models


class Empresa(models.Model):
    rut = models.CharField(max_length=12, unique=True)
    razon_social = models.CharField(max_length=200)

    def __str__(self):
        return f"{self.razon_social} ({self.rut})"


class TipoDocumentoEmpresa(models.Model):
    empresa = models.ForeignKey(Empresa, on_delete=models.CASCADE, related_name="tipos_documento")
    codigo_sii = models.IntegerField()
    nombre = models.CharField(max_length=100)

    class Meta:
        unique_together = ("empresa", "codigo_sii")

    def __str__(self):
        return f"{self.empresa.rut} {self.codigo_sii} - {self.nombre}"


class AuxiliarEmpresa(models.Model):
    empresa = models.ForeignKey(Empresa, on_delete=models.CASCADE, related_name="auxiliares")
    rut = models.CharField(max_length=12)
    razon_social = models.CharField(max_length=200)

    class Meta:
        unique_together = ("empresa", "rut")

    def __str__(self):
        return f"{self.empresa.rut} {self.rut} - {self.razon_social}"