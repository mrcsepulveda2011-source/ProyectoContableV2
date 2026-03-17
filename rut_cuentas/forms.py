from django import forms


class CargaMasivaRutForm(forms.Form):
    archivo = forms.FileField(label="Archivo CSV")