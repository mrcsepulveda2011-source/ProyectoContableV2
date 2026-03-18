from django.db import migrations


def create_master(apps, schema_editor):
    User = apps.get_model("auth", "User")

    email = "admin@admin.cl"
    password = "admin123"

    if not User.objects.filter(email=email).exists():
        User.objects.create(
            email=email,
            password=password,
            is_active=True,
            is_staff=True,
            is_superuser=True,
           
        )


def delete_master(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    User.objects.filter(email="admin@admin.cl").delete()


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(create_master, delete_master),
    ]