from odoo.tests import TransactionCase

class TestAccountMoveActionPost(TransactionCase):

    def setUp(self):
        super().setUp()

        # Partner
        self.partner = self.env["res.partner"].create({
            "name": "Test Partner",
        })

        # Product
        self.product = self.env["product.product"].create({
            "name": "Test Product",
            "list_price": 100,
        })

        # Sale Order with line
        self.sale_order = self.env["sale.order"].create({
            "partner_id": self.partner.id,
        })
        self.sale_order_line = self.env["sale.order.line"].create({
            "order_id": self.sale_order.id,
            "product_id": self.product.id,
            "product_uom_qty": 1,
            "price_unit": 100,
        })
        self.sale_order.action_confirm()

        # Commission Line — now including required commission_user_id
        self.commission_line = self.env["app.commission.line"].create({
            "commission_user_id": self.env.user.id,
            "sale_id": self.sale_order.id,
            "state": "sale",
            "commission_amount": 50.0,
        })

        # Invoice tied to the sale order line
        self.invoice = self.env["account.move"].create({
            "move_type": "out_invoice",
            "partner_id": self.partner.id,
            "invoice_line_ids": [
                (0, 0, {
                    "product_id": self.product.id,
                    "quantity": 1,
                    "price_unit": 100,
                    "sale_line_ids": [(6, 0, [self.sale_order_line.id])]
                })
            ]
        })

    def test_action_post_updates_commission_line(self):
        """ Posting the invoice should update commission line state and move_id """

        # Initial state should now be 'sale'
        self.assertEqual(self.commission_line.state, "sale")
        self.assertFalse(self.commission_line.move_id)

        # Post the invoice
        self.invoice.action_post()

        # Reload updated record
        self.commission_line.refresh()

        # Assertions
        self.assertEqual(self.commission_line.state, "invoiced")
        self.assertEqual(self.commission_line.move_id, self.invoice)
