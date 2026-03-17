from django import forms
from django.forms import BaseInlineFormSet, inlineformset_factory
from django.core.exceptions import ValidationError

from .models import Comprobante, ComprobanteLinea
from empresas.models import AuxiliarEmpresa, TipoDocumentoEmpresa


class ComprobanteForm(forms.ModelForm):
    class Meta:
        model = Comprobante
        fields = ["fecha", "glosa"]


class ComprobanteLineaForm(forms.ModelForm):
    class Meta:
        model = ComprobanteLinea
        fields = [
            "cuenta",
            "debe",
            "haber",
            "auxiliar_empresa",
            "tipo_documento",
            "numero_documento",
            "detalle",
        ]

    def __init__(self, *args, empresa=None, **kwargs):
        super().__init__(*args, **kwargs)

        if empresa is not None:
            self.fields["cuenta"].queryset = (
                self.fields["cuenta"]
                .queryset
                .filter(empresa=empresa, activa=True, hijos__isnull=True)
                .distinct()
            )

            self.fields["auxiliar_empresa"].queryset = (
                AuxiliarEmpresa.objects
                .filter(empresa=empresa, activo=True)
                .select_related("auxiliar")
                .order_by("auxiliar__razon_social")
            )

            self.fields["tipo_documento"].queryset = (
                TipoDocumento.objects
                .filter(empresa=empresa, activo=True)
                .order_by("codigo_sii")
            )

        self.fields["auxiliar_empresa"].required = False
        self.fields["tipo_documento"].required = False
        self.fields["numero_documento"].required = False


class BaseComprobanteLineaFormSet(BaseInlineFormSet):
    def __init__(self, *args, empresa=None, **kwargs):
        self.empresa = empresa
        super().__init__(*args, **kwargs)

        for f in self.forms:
            if self.empresa is not None and "cuenta" in f.fields:
                f.fields["cuenta"].queryset = (
                    f.fields["cuenta"]
                    .queryset
                    .filter(empresa=self.empresa, activa=True, hijos__isnull=True)
                    .distinct()
                )

    def clean(self):
        super().clean()

        any_line = False

        for form in self.forms:
            if not hasattr(form, "cleaned_data"):
                continue
            if form.cleaned_data.get("DELETE"):
                continue

            cuenta = form.cleaned_data.get("cuenta")
            debe = form.cleaned_data.get("debe") or 0
            haber = form.cleaned_data.get("haber") or 0
            aux = form.cleaned_data.get("auxiliar_empresa")
            tipo = form.cleaned_data.get("tipo_documento")
            num = (form.cleaned_data.get("numero_documento") or "").strip()
            det = (form.cleaned_data.get("detalle") or "").strip()

            if not cuenta and debe == 0 and haber == 0 and not aux and not tipo and num == "" and det == "":
                continue

            any_line = True

            if debe < 0 or haber < 0:
                raise ValidationError("No se permiten valores negativos.")

            if debe > 0 and haber > 0:
                raise ValidationError("Una línea no puede tener Debe y Haber.")

            if debe == 0 and haber == 0:
                raise ValidationError("Debe ingresar Debe o Haber.")

        if not any_line:
            raise ValidationError("Debe ingresar al menos una línea.")


ComprobanteLineaFormSet = inlineformset_factory(
    Comprobante,
    ComprobanteLinea,
    form=ComprobanteLineaForm,
    formset=BaseComprobanteLineaFormSet,
    extra=6,
    can_delete=True,
)