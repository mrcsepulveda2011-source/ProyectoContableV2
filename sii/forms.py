from django import forms
from .models import RutCuentaMap
from plan_cuentas.models import CuentaEmpresa


class RutCuentaMapForm(forms.ModelForm):
    class Meta:
        model = RutCuentaMap
        fields = ["rut", "nombre", "cuenta_contable", "activo"]

    def __init__(self, *args, empresa=None, **kwargs):
        super().__init__(*args, **kwargs)
        if empresa is not None:
            self.fields["cuenta_contable"].queryset = CuentaEmpresa.objects.filter(empresa=empresa)
        else:
            self.fields["cuenta_contable"].queryset = CuentaEmpresa.objects.none()


class CargaMasivaRutForm(forms.Form):
    archivo = forms.FileField()