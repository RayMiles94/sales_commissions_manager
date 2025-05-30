# -*- coding: utf-8 -*-

from odoo import models, fields
from odoo.exceptions import UserError


class saleorder(models.Model):
    _inherit = 'sale.order'

    commission_id = fields.Many2one(string="Commission", comodel_name='app.commission.type')
    #commission_amount_total = fields.Monetary(string="Total", store=True, compute='_commission_amount_total', tracking=4)


    def action_confirm(self):
        res = super().action_confirm()
        com_model = self.env['app.commission.line'].sudo()
        for order in self:
            salesperson = order.user_id
            if not salesperson:
                continue
            commission_id = self.env['app.commission'].sudo().search([
                ('saleperson', '=', salesperson.id),
                ('commission_category', '=', 'individual'),
                ('state', '=', 'active'),
            ])
            exist = self.create_commission_enitity(com_model, commission_id, order, salesperson)
            parent = exist.commission_id.parent
            while parent:
                self.create_commission_enitity(com_model, commission_id, order, salesperson)
                parent = parent.parent
        return res

    def create_commission_enitity(self, com_model, commission_id, order, salesperson):

        if commission_id.commission_paying_type == 'fixed':
            rate = commission_id.fix_qty
            commission = order.amount_total * (commission_id.fix_qty / 100)
        else:
            total = 0
            for line in order.order_line:
                total += (line.product_uom_price * line.price_unit) * (commission_id.unit_qty / 100)
            commission = total
            rate = commission_id.fix_qty
        exist = com_model.search([
            ('commission_id', '=', commission_id.id),
            ('salesperson_id', '=', salesperson.id),
            ('sale_id', '=', order.id)
        ])

        if len(exist) == 0:
            category = commission_id.commission_category
            create_body = {
                'commission_id': commission_id.id,
                'sale_id': order.id,
                'commission_amount': commission,
                'commission_rate': rate,
                'move_id': False,
                'reason': ''
            }
            if category == 'individual':
                create_body['salesperson_id'] =  salesperson.id
                create_body['reason'] = 'individual'
            elif commission_id.commission_category == 'leader':
                create_body['salesperson_id'] = commission_id.sale_manager
                create_body['reason'] = 'leader'
            elif commission_id.commission_category == 'regional':
                create_body['salesperson_id'] = commission_id.regional_manager
                create_body['reason'] = 'regional'
            exist = com_model.create(create_body)
        return exist
