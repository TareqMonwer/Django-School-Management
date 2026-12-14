from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from django_school_management.accounts.constants import (
    AccountTypesEnum,
    ProfileApprovalStatusEnum,
)


User = get_user_model()


class UserUpdateViewAccessTests(TestCase):
    """Only admins and superusers may change another user's
    role, approval status or staff flag."""

    @classmethod
    def setUpTestData(cls):
        cls.target = User.objects.create_user(
            username='target', password='test-pass-123',
        )
        cls.student = User.objects.create_user(
            username='student1', password='test-pass-123',
            requested_role=AccountTypesEnum.student.value,
            approval_status=ProfileApprovalStatusEnum.approved.value,
        )
        cls.url = reverse('account:user_change', args=[cls.target.pk])
        cls.escalation = {
            'username': 'target',
            'email': 'target@example.com',
            'first_name': '',
            'last_name': '',
            'requested_role': AccountTypesEnum.admin.value,
            'approval_status': ProfileApprovalStatusEnum.approved.value,
            'is_staff': 'on',
        }

    def assert_not_escalated(self):
        self.target.refresh_from_db()
        self.assertFalse(self.target.is_staff)
        self.assertNotEqual(self.target.requested_role, AccountTypesEnum.admin.value)

    def test_anonymous_user_cannot_open_or_post(self):
        self.assertEqual(self.client.get(self.url).status_code, 302)
        response = self.client.post(self.url, self.escalation)
        self.assertEqual(response.status_code, 302)
        self.assert_not_escalated()

    def test_non_admin_user_cannot_post(self):
        self.client.force_login(self.student)
        response = self.client.post(self.url, self.escalation)
        self.assertEqual(response.status_code, 403)
        self.assert_not_escalated()
