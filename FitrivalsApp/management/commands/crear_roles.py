from django.contrib.auth.models import Group, Permission, User
from django.core.management.base import BaseCommand
from django.db import transaction

MODELOS = ['usuario', 'circulo', 'invitacioncirculo', 'ejercicio', 'entrenamiento', 'entrenamientoejercicio', 'reto']

ROLES = {
    'Gestor de contenido': {
        'ejercicio': ['view', 'add', 'change', 'delete'],
        'reto': ['view', 'add', 'change', 'delete'],
    },
    'Moderador de comunidad': {
        'usuario': ['view', 'change'],
        'circulo': ['view', 'change', 'delete'],
        'invitacioncirculo': ['view', 'delete'],
        'entrenamiento': ['view', 'delete'],
        'entrenamientoejercicio': ['view', 'delete'],
    },
    'Auditor': {modelo: ['view'] for modelo in MODELOS},
}

STAFF = [
    ('gestor', 'Gestor de contenido'),
    ('moderador', 'Moderador de comunidad'),
    ('auditor', 'Auditor'),
]

PASSWORD_DEMO = 'Fitrivals1234'


class Command(BaseCommand):
    help = 'Crea los grupos de administración y tres usuarios de ejemplo (gestor, moderador, auditor)'

    @transaction.atomic
    def handle(self, *args, **options):
        for nombre, permisos in ROLES.items():
            grupo, _ = Group.objects.get_or_create(name=nombre)
            codenames = [f'{accion}_{modelo}' for modelo, acciones in permisos.items() for accion in acciones]
            encontrados = Permission.objects.filter(
                content_type__app_label='FitrivalsApp', codename__in=codenames)
            grupo.permissions.set(encontrados)

        for username, grupo_nombre in STAFF:
            usuario, creado = User.objects.get_or_create(
                username=username, defaults={'is_staff': True, 'email': f'{username}@fitrivals.test'})
            if creado:
                usuario.set_password(PASSWORD_DEMO)
                usuario.save()
            usuario.groups.set([Group.objects.get(name=grupo_nombre)])

        if options.get('verbosity', 1) > 0:
            self.stdout.write(self.style.SUCCESS(
                f'{Group.objects.count()} grupos y {len(STAFF)} usuarios de administración listos'))