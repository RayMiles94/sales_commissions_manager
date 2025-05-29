# -*- coding: utf-8 -*-

from odoo import models, fields, api


class saleorder(models.Model):
    _inherit = 'sale.order'

    commission_id = fields.Many2one(string="Commission", comodel_name='app.commission.type')
    commission_amount_total = fields.Monetary(string="Total", store=True, compute='_commission_amount_total', tracking=4)

    @api.depends('amount_total')
    def commission_amount_total(self):
        pass
