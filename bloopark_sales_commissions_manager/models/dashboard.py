# -*- coding: utf-8 -*-

from odoo import models


class dashboard(models.AbstractModel):
    _name = 'app.commission.dashboard'
    _description = 'Commission Dashboard'

    def load_data(self):
        crm_tam = self.env['crm.team'].sudo()
        user_model = self.env['res.users'].sudo()

        json_teams = [{ "id": t.id, "name": t.name} for t in crm_tam.search([])]
        seen = set()
        json_team_leader = []
        for t in crm_tam.search([]):
            item = {"id": t.id, "name": t.user_id.name}
            key = (item["id"], item["name"])
            if key not in seen:
                seen.add(key)
                json_team_leader.append(item)
        region_domain = [('is_sales_regional_manager', '=', True)]
        json_regions = [ { "id": u.id, "name" : u.name }
                         for u in user_model.search(region_domain)]
        return {
            "teams": json_teams,
            "team_leaders": json_team_leader,
            "regions": json_regions
        }

