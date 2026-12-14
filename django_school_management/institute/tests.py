import tempfile
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management import CommandError, call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from django_school_management.accounts.constants import (
    AccountTypesEnum,
    ProfileApprovalStatusEnum,
)
from django_school_management.institute.models import InstituteProfile
from django_school_management.students.models import Student


User = get_user_model()


class InstituteSettingsAccessTests(TestCase):
    """Institute settings pages are for admins and superusers only."""

    @classmethod
    def setUpTestData(cls):
        cls.teacher = User.objects.create_user(
            username='teacher1', password='test-pass-123',
            requested_role=AccountTypesEnum.teacher.value,
            approval_status=ProfileApprovalStatusEnum.approved.value,
        )
        cls.urls = [
            reverse('institute:institute_profile_list'),
            reverse('institute:setup_school'),
            reverse('institute:institute_config', args=[1]),
            reverse('institute:institute_detail', args=[1]),
            reverse('institute:set_default_institute', args=[1]),
        ]

    def test_anonymous_user_is_redirected_to_login(self):
        for url in self.urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 302)

    def test_non_admin_user_is_denied(self):
        self.client.force_login(self.teacher)
        for url in self.urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)


class LoadDemoDataCommandTests(TestCase):
    """The demo school fixture loads into a fresh database."""

    def test_loads_demo_school_and_copies_images(self):
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                call_command('load_demo_data', verbosity=0)
                self.assertTrue((Path(media_root) / 'demo' / 'logo.png').exists())

        institute = InstituteProfile.objects.get()
        self.assertEqual(institute.name, 'Greenfield Model School')
        self.assertTrue(institute.onboarding_completed)
        self.assertEqual(Student.objects.count(), 36)

        admin = User.objects.get(username='demosuperuser')
        self.assertTrue(admin.check_password('demo@123'))
        self.assertTrue(admin.groups.filter(name='admin').exists())
        self.assertTrue(self.client.login(username='demosuperuser', password='demo@123'))

    def test_refuses_to_load_over_an_existing_institute(self):
        InstituteProfile.objects.create(name='Existing School', logo='x.png')
        with self.assertRaises(CommandError):
            call_command('load_demo_data', verbosity=0)
