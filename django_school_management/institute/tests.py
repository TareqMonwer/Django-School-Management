from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from django_school_management.accounts.constants import (
    AccountTypesEnum,
    ProfileApprovalStatusEnum,
)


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
