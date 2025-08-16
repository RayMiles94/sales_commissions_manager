from odoo.tests.common import TransactionCase


class TestCommissionDashboard(TransactionCase):

    def setUp(self):
        super().setUp()
        # Get the dashboard model
        self.dashboard = self.env['app.commission.dashboard']

    def test_get_euro_display(self):
        """Test that get_euro_display formats numbers to 2 decimal places."""
        amount = 1234.567
        formatted = self.dashboard.get_euro_display(amount)
        self.assertEqual(formatted, '1234.57', "Should round to 2 decimal places")

    def test_get_comission_line(self):
        """Test that get_comission_line returns the correct model."""
        model = self.dashboard.get_comission_line()
        self.assertEqual(model._name, 'app.commission.line', "Should return the commission line model")
