from odoo.tests.common import TransactionCase
from unittest.mock import MagicMock
from unittest.mock import patch

class TestSaleOrderCommissions(TransactionCase):

    def setUp(self):
        super().setUp()
        # Create a partner for the sale order
        self.partner = self.env['res.partner'].create({
            'name': 'Test Customer',
        })
        # Create a sale order with the required partner_id
        self.sale_order = self.env['sale.order'].create({
            'name': 'SO001',
            'partner_id': self.partner.id,  # mandatory
            'user_id': self.env.user.id,
            'amount_total': 1000,
        })

    def test_action_confirm_creates_commissions(self):
        with patch('odoo.addons.bloopark_sales_commissions_manager.models.sale_order.saleorder.commission_factory') as mock_factory:
            self.sale_order.action_confirm()
            mock_factory.assert_called()  # ensure it was called

    def test_commission_factory_calls_create_commission_entity(self):
        # Create a dummy commission record
        object_to_create = {
            'name': 'Test Commission',
            'commission_category': 'individual',
            'state': 'active',
        }
        commission = self.env['app.commission'].create(object_to_create)

        line_model = self.env['app.commission.line']

        with patch(
                'odoo.addons.bloopark_sales_commissions_manager.models.sale_order.saleorder.create_commission_enitity'
        ) as mock_create:
            self.sale_order.commission_factory(commission, line_model, self.sale_order, self.env.user)
            mock_create.assert_called()  # now it will be called

    def test_create_commission_enitity_individual(self):
        """Test individual_factory is used in create_commission_enitity."""
        mock_line_model = MagicMock()
        mock_commission = MagicMock()
        mock_commission.commission_category = 'individual'
        mock_commission.commission_paying_type = 'fixed'
        mock_commission.fix_qty = 10
        result = self.sale_order.create_commission_enitity(mock_line_model, mock_commission, self.sale_order, self.env.user)
        self.assertTrue(result, "Should return a commission line entity")

    def test_splitting_factory_creates_lines_for_team_members(self):
        """Test splitting_factory generates lines for each member of the sales team."""
        mock_line_model = MagicMock()
        mock_order = MagicMock()
        mock_order.amount_total = 1000
        mock_user = MagicMock()
        mock_team_member = MagicMock(id=1)
        mock_user.sale_team.member_ids = [mock_team_member]
        mock_commission = MagicMock()
        mock_commission.sale_team = mock_user.sale_team
        mock_commission.fix_qty = 10
        self.sale_order.splitting_factory(mock_line_model, mock_commission, [], {}, mock_order)
        self.assertTrue(mock_line_model.create.called, "Should create commission lines for team members")
