# -*- coding: utf-8 -*-
import odoo.exceptions
from odoo import models, fields


class accountmove(models.Model):
    _inherit = 'account.move'

    def action_post(self):
        for move in self:
            sale_orders = move.invoice_line_ids.mapped('sale_line_ids.order_id')
            sale_orders = sale_orders.filtered(lambda so: so.state != 'cancel')
            if sale_orders:
                for order in sale_orders:
                    x_commission = self.env['app.commission.line'].sudo()
                    for x in x_commission.search([('sale_id', '=', order.id)]):
                        x.write({'state':'invoiced'})
        super().action_post()
