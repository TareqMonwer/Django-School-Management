import shutil
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db.models.signals import post_save
from django.core.management.base import BaseCommand, CommandError
from rolepermissions.roles import AbstractUserRole

from django_school_management.accounts.signals import assign_all_permissions_to_superuser
from django_school_management.institute.models import City, InstituteProfile


FIXTURES_DIR = Path(__file__).resolve().parents[2] / 'fixtures'
DEMO_FIXTURE = FIXTURES_DIR / 'demo_school.json'
DEMO_MEDIA = FIXTURES_DIR / 'demo_media' / 'demo'


class Command(BaseCommand):
    help = (
        'Load a demo school (Greenfield Model School) with teachers, '
        'applicants, students, results, notices, articles and payments. '
        'Meant for a fresh database in local development or demos.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Load even if an institute already exists. Rows with the '
                 'same primary keys as the demo data will be overwritten.',
        )

    def handle(self, *args, **options):
        if InstituteProfile.objects.exists() and not options['force']:
            raise CommandError(
                'This database already has an institute. The demo data is '
                'meant for a fresh database; rerun with --force to load it '
                'anyway (rows with matching IDs will be overwritten).'
            )

        # Groups and cities the fixture refers to (same as seed.py).
        for role in AbstractUserRole.__subclasses__():
            role.get_or_create_group()
        if not City.objects.filter(country='BD').exists():
            call_command('loaddata', 'bd_cities.json', verbosity=0)

        media_target = Path(settings.MEDIA_ROOT) / 'demo'
        media_target.mkdir(parents=True, exist_ok=True)
        for image in DEMO_MEDIA.iterdir():
            shutil.copy2(image, media_target / image.name)
        self.stdout.write(f'Copied demo images to {media_target}')

        # The fixture already has each user's profile and role group. The
        # user post_save handler would try to create them again and reads
        # rows that loaddata hasn't inserted yet, so pause it while loading.
        user_model = get_user_model()
        post_save.disconnect(assign_all_permissions_to_superuser, sender=user_model)
        try:
            call_command('loaddata', str(DEMO_FIXTURE), verbosity=1)
        finally:
            post_save.connect(assign_all_permissions_to_superuser, sender=user_model)

        self.stdout.write(self.style.SUCCESS(
            'Demo data loaded. Sign in with demosuperuser@example.com / demo@123 '
            '(other demo accounts use the same password).'
        ))
