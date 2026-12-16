from unittest.mock import patch

from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase, override_settings

from .utils import mailchimp_functions


class MailchimpSubscriptionTests(SimpleTestCase):
    @override_settings(
        USE_MAILCHIMP=True,
        MAILCHIMP_API_KEY="test-api-key",
        MAILCHIMP_DATA_CENTER="us1",
        MAILCHIMP_LIST_ID="test-list",
    )
    def test_subscribe_uses_https_and_requires_confirmation(self):
        with patch.object(mailchimp_functions.requests, "post") as post:
            post.return_value.status_code = 200
            post.return_value.json.return_value = {"status": "pending"}

            result = mailchimp_functions.subscribe("person@example.com")

        post.assert_called_once_with(
            "https://us1.api.mailchimp.com/3.0/lists/test-list/members",
            auth=("", "test-api-key"),
            json={
                "email_address": "person@example.com",
                "status": "pending",
            },
        )
        self.assertEqual(result, (200, {"status": "pending"}))

    @override_settings(USE_MAILCHIMP=False)
    def test_subscribe_rejects_disabled_integration(self):
        with self.assertRaises(ImproperlyConfigured):
            mailchimp_functions.subscribe("person@example.com")
