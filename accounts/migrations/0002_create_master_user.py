from django.db import migrations
from django.conf import settings


def create_master(apps, schema_editor):
    User = apps.get_model("auth", "User")
    Perfil = apps.get_model("accounts", "Perfil")

    username = "master"
    password = settings.MASTER_PASSWORD

    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            "is_staff": True,
            "is_superuser": True,
        },
    )

    if created:
        user.set_password(password)
        user.save()

    Perfil.objects.get_or_create(
        user=user,
        defaults={"rol": "MASTER"},
    )


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0001_initial"),
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [
        migrations.RunPython(create_master),
    ]
