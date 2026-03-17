from django.apps import AppConfig


class PlanCuentasConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "plan_cuentas"

    def ready(self):
        # Conecta signals (clonado de plan al crear empresa)
        from . import signals  # noqa: F401
