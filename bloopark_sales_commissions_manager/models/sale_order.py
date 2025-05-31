# -*- coding: utf-8 -*-

from odoo import models, fields


class saleorder(models.Model):
    _inherit = 'sale.order'

    def action_confirm(self):
        res = super().action_confirm()
        line_model = self.env['app.commission.line'].sudo()
        for order in self:
            salesperson = order.user_id
            if not salesperson:
                continue
            commission_id = self.env['app.commission'].sudo().search([
                ('saleperson', '=', salesperson.id),
                ('commission_category', '=', 'individual'),
                ('state', '=', 'active'),
            ])
            if len(commission_id) > 0:
                self.create_commission_enitity(line_model, commission_id, order, salesperson)
                parent = commission_id.parent
                while parent:
                    self.create_commission_enitity(line_model, parent, order, salesperson)
                    parent = parent.parent
        return res

    def splitting_compute(self):
        pass

    def create_commission_enitity(self, com_model, commission_id, order, salesperson):
        crm_team = self.env['crm.team'].sudo()
        exist = com_model.search([
            ('commission_id', '=', commission_id.id),
            ('commission_user_id', '=', salesperson.id),
            ('sale_id', '=', order.id)
        ])
        commission = 0
        rate = 0
        if len(exist) == 0:
            category = commission_id.commission_category
            create_body = {}
            if category == 'individual':
                if commission_id.commission_paying_type == 'fixed':
                    commission = order.amount_total * (commission_id.fix_qty / 100)
                else:
                    commission = sum(
                        (line.product_uom_qty * line.price_unit) * (commission_id.unit_qty / 100)
                        for line in order.order_line
                    )
                rate = commission_id.fix_qty
                create_body['commission_user_id'] =  salesperson.id
                create_body['reason'] = 'individual'
                create_body['sale_team'] = commission_id.sale_team.id if  commission_id.sale_team else False
            elif commission_id.commission_category == 'leader':
                totals = [
                    sum(line.commission_amount for line in com_model.search([('commission_user_id', '=', child.id)]))
                    for child in commission_id.sale_team.member_ids
                ]
                commission = sum(totals) * (commission_id.fix_qty / 100)
                rate = commission_id.fix_qty
                create_body['commission_user_id'] = commission_id.sale_manager.id
                create_body['reason'] = 'leader'
                create_body['sale_team'] = commission_id.sale_team.id if  commission_id.sale_team else False
            elif commission_id.commission_category == 'regional':
                teams = crm_team.search([('regional_manager', '=', commission_id.regional_manager.id)])
                totals = [
                    c.commission_amount
                    for t in teams
                    for c in com_model.search([('commission_user_id', '=', t.user_id.id)])
                ]
                commission = sum(totals) * (commission_id.fix_qty / 100)
                rate = commission_id.fix_qty
                create_body['commission_user_id'] = commission_id.regional_manager.id
                create_body['reason'] = 'regional'
            elif commission_id.commission_category == 'splitting':
                pass
            create_body['commission_id'] =  commission_id.id
            create_body['sale_id'] =  order.id
            create_body['commission_amount'] =  commission
            create_body['commission_rate']= rate
            create_body['move_id']= False
            exist = com_model.create(create_body)
        return exist
