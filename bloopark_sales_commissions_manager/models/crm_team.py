# -*- coding: utf-8 -*-

from odoo import models, fields


class crm_team(models.Model):
    _inherit = 'crm.team'

    regional_manager = fields.Many2one(string='Regional manager', comodel_name='res.users')
