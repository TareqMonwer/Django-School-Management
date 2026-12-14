from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from django_school_management.accounts.constants import (
    AccountTypesEnum,
    ProfileApprovalStatusEnum,
)
from .models import SSLPayment


User = get_user_model()


def make_user(username, role, approved=True):
    return User.objects.create_user(
        username=username,
        password='test-pass-123',
        requested_role=role,
        approval_status=(
            ProfileApprovalStatusEnum.approved.value
            if approved else ProfileApprovalStatusEnum.pending.value
        ),
    )


class DashboardSSLPaymentsAccessTests(TestCase):
    """The payments dashboard lists payer details, so only
    admins, superusers and academic officers may open it."""

    @classmethod
    def setUpTestData(cls):
        cls.url = reverse('payments:dashboard_ssl_payments_list')
        SSLPayment.objects.create(
            transaction_id=1001,
            payer='Private Payer',
            received_amount=Decimal('500.00'),
            pay_reason='admission',
            payer_mobile='01700000000',
            payer_email='payer@example.com',
            payer_city='Dhaka',
            payer_country='Bangladesh',
        )
        cls.student = make_user('student1', AccountTypesEnum.student.value)
        cls.officer = make_user('officer1', AccountTypesEnum.academic_officer.value)

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertNotContains(response, 'Private Payer', status_code=302)

    def test_non_administrative_user_is_denied(self):
        self.client.force_login(self.student)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 403)

    def test_academic_officer_can_view_payments(self):
        self.client.force_login(self.officer)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Private Payer')
