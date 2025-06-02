from odoo import models


class accountmove(models.Model):
    _inherit = "account.move"

    def action_post(self):
        for move in self:
            sale_orders = move.invoice_line_ids.mapped("sale_line_ids.order_id")
            sale_orders = sale_orders.filtered(lambda so: so.state != "cancel")
            if sale_orders:
                for order in sale_orders:
                    commission_model = self.env["app.commission.line"].sudo()
                    for x in commission_model.search([("sale_id", "=", order.id)]):
                        x.write({"state": "invoiced", "move_id": move.id})
        super().action_post()
