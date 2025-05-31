# -*- coding: utf-8 -*-

from odoo import models, fields



class res_users(models.Model):
    _inherit = 'res.users'

    is_sales_regional_manager = fields.Boolean(string="Sales Regional manager")
    is_team_lead = fields.Boolean(string="Team lead")
