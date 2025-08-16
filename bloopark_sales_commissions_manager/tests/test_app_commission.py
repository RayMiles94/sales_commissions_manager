# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase

class TestCommissionModels(TransactionCase):

    def setUp(self):
        super().setUp()
        # Create a user to act as beneficiary
        self.user = self.env['res.users'].create({'name': 'Commission User', 'login': 'comm_user'})
        # Create a CRM team
        self.team = self.env['crm.team'].create({'name': 'Sales Team'})
        # Create a commission type
        self.commission_type = self.env['app.commission.type'].create({'name': 'Standard Rate'})
        # Create the main commission record
        self.commission = self.env['app.commission'].create({
            'name': 'Comm Plan 1',
            'commission_type': self.commission_type.id,
            'sale_team': self.team.id,
            'saleperson': self.user.id,
            'commission_paying_type': 'fixed',
            'fix_qty': 12.5,
        })
        # Create a dummy sale.order to link into commission line
        self.sale = self.env['sale.order'].create({
            'partner_id': self.env.ref('base.partner_root').id,
            'team_id': self.team.id,
        })
        # Create a commission line
        self.comm_line = self.env['app.commission.line'].create({
            'commission_id': self.commission.id,
            'commission_user_id': self.user.id,
            'sale_id': self.sale.id,
            'commission_amount': 50.0,
            'sale_team': self.team.id,
        })

    def test_commission_state_transitions(self):
        # Default state should be 'draft'
        self.assertEqual(self.commission.state, 'draft')
        # Confirm action
        self.commission.action_confirm()
        self.assertEqual(self.commission.state, 'active')
        # Done action
        self.commission.action_done()
        self.assertEqual(self.commission.state, 'done')
        # Reset action
        self.commission.action_reset()
        self.assertEqual(self.commission.state, 'draft')

    def test_commission_line_defaults_and_link(self):
        # Ensure commission line reads correctly
        self.assertEqual(self.comm_line.commission_id, self.commission)
        self.assertEqual(self.comm_line.commission_user_id, self.user)
        self.assertEqual(self.comm_line.sale_id, self.sale)
        self.assertEqual(self.comm_line.state, 'sale')
        # Default commission_rate
        self.assertEqual(self.comm_line.commission_rate, 5.0)

    def test_commission_type_persistence(self):
        # Commission type should be correctly set
        self.assertEqual(self.commission.commission_type, self.commission_type)
        self.assertEqual(self.commission_type.name, 'Standard Rate')
