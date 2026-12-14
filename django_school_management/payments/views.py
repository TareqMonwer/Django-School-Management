from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django_filters.views import FilterView
from django_tables2.views import SingleTableMixin

from permission_handlers.administrative import user_is_admin_su_or_ac_officer
from .models import SSLPayment
from .tables import SSLPaymentTable
from .filters import SSLPaymentFilter


class DashboardSSLPaymentsList(LoginRequiredMixin, UserPassesTestMixin, SingleTableMixin, FilterView):
    model = SSLPayment
    table_class = SSLPaymentTable
    template_name = 'payments/dashboard/sslpayments.html'
    filterset_class = SSLPaymentFilter

    def test_func(self):
        return user_is_admin_su_or_ac_officer(self.request.user)

dashboard_ssl_payments_list = DashboardSSLPaymentsList.as_view()