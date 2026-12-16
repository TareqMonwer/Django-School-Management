import requests
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


def subscribe(email):
    if not settings.USE_MAILCHIMP:
        raise ImproperlyConfigured("Mailchimp is not enabled.")

    members_endpoint = (
        f"https://{settings.MAILCHIMP_DATA_CENTER}.api.mailchimp.com/3.0/"
        f"lists/{settings.MAILCHIMP_LIST_ID}/members"
    )
    data = {
        "email_address": email,
        "status": "pending"
    }
    try:
        response = requests.post(
            members_endpoint,
            auth=("", settings.MAILCHIMP_API_KEY),
            json=data
        )
    except requests.RequestException as exc:
        raise RuntimeError("Unable to subscribe with Mailchimp.") from exc

    return response.status_code, response.json()