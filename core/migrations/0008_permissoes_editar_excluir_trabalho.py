from django.db import migrations


GROUP_NAME = 'Gerenciador de trabalhos'
CONTENT_TYPE_MODEL = 'trabalhorealizado'
PERMISSIONS = (
    ('change_trabalhorealizado', 'Can change trabalho realizado'),
    ('delete_trabalhorealizado', 'Can delete trabalho realizado'),
)


def add_work_management_permissions(apps, schema_editor):
    alias = schema_editor.connection.alias
    Group = apps.get_model('auth', 'Group')
    Permission = apps.get_model('auth', 'Permission')
    ContentType = apps.get_model('contenttypes', 'ContentType')

    content_type, _ = ContentType.objects.using(alias).get_or_create(
        app_label='core',
        model=CONTENT_TYPE_MODEL,
    )
    group, _ = Group.objects.using(alias).get_or_create(name=GROUP_NAME)

    for codename, name in PERMISSIONS:
        permission, _ = Permission.objects.using(alias).get_or_create(
            content_type=content_type,
            codename=codename,
            defaults={'name': name},
        )
        group.permissions.add(permission)


def remove_work_management_permissions(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Permission = apps.get_model('auth', 'Permission')
    alias = schema_editor.connection.alias
    group = Group.objects.using(alias).filter(name=GROUP_NAME).first()
    if group is None:
        return

    permissions = Permission.objects.using(alias).filter(
        content_type__app_label='core',
        content_type__model=CONTENT_TYPE_MODEL,
        codename__in=[codename for codename, _ in PERMISSIONS],
    )
    group.permissions.remove(*permissions)


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0007_permissao_excluir_avaliacao'),
    ]

    operations = [
        migrations.RunPython(
            add_work_management_permissions,
            remove_work_management_permissions,
        ),
    ]
