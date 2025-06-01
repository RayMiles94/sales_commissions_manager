from odoo import models


class saleorder(models.Model):
    _inherit = "sale.order"

    def action_confirm(self):
        res = super().action_confirm()
        line_model = self.env["app.commission.line"].sudo()
        app_com = self.env["app.commission"].sudo()
        for order in self:
            salesperson = order.user_id
            if not salesperson:
                continue
            commission_id = app_com.search(
                [
                    ("saleperson", "=", salesperson.id),
                    ("commission_category", "=", "individual"),
                    ("state", "=", "active"),
                ]
            )
            self.commission_factory(commission_id, line_model, order, salesperson)
            team_id = order.team_id
            if not team_id:
                continue
            commission_id = app_com.search(
                [
                    ("sale_team", "=", team_id.id),
                    ("commission_category", "=", "splitting"),
                    ("state", "=", "active"),
                ]
            )
            self.commission_factory(commission_id, line_model, order, salesperson)
        return res

    def commission_factory(self, commission_id, line_model, order, salesperson):
        if len(commission_id) > 0:
            self.create_commission_enitity(
                line_model, commission_id, order, salesperson
            )
            parent = commission_id.parent
            while parent:
                self.create_commission_enitity(line_model, parent, order, salesperson)
                parent = parent.parent

    def splitting_compute(self):
        pass

    def create_commission_enitity(self, com_model, commission_id, order, salesperson):
        crm_team = self.env["crm.team"].sudo()
        exist = com_model.search(
            [
                ("commission_id", "=", commission_id.id),
                ("commission_user_id", "=", salesperson.id),
                ("sale_id", "=", order.id),
            ]
        )
        commission = 0
        rate = 0
        if len(exist) == 0:
            category = commission_id.commission_category
            object = {}
            if category == "individual":
                if commission_id.commission_paying_type == "fixed":
                    commission = order.amount_total * (commission_id.fix_qty / 100)
                else:
                    commission = sum(
                        (line.product_uom_qty * line.price_unit)
                        * (commission_id.unit_qty / 100)
                        for line in order.order_line
                    )
                rate = commission_id.fix_qty
                object["commission_user_id"] = salesperson.id
                object["reason"] = "individual"
                object["sale_team"] = (
                    commission_id.sale_team.id if commission_id.sale_team else False
                )
            elif commission_id.commission_category == "leader":
                totals = [
                    sum(
                        line.commission_amount
                        for line in com_model.search(
                            [("commission_user_id", "=", child.id)]
                        )
                    )
                    for child in commission_id.sale_team.member_ids
                ]
                commission = sum(totals) * (commission_id.fix_qty / 100)
                rate = commission_id.fix_qty
                object["commission_user_id"] = commission_id.sale_manager.id
                object["reason"] = "leader"
                object["sale_team"] = (
                    commission_id.sale_team.id if commission_id.sale_team else False
                )
            elif commission_id.commission_category == "regional":
                teams = crm_team.search(
                    [("regional_manager", "=", commission_id.regional_manager.id)]
                )
                totals = [
                    c.commission_amount
                    for t in teams
                    for c in com_model.search(
                        [("commission_user_id", "=", t.user_id.id)]
                    )
                ]
                commission = sum(totals) * (commission_id.fix_qty / 100)
                rate = commission_id.fix_qty
                object["commission_user_id"] = commission_id.regional_manager.id
                object["reason"] = "regional"
            elif commission_id.commission_category == "splitting":
                team = commission_id.sale_team
                for child in team.member_ids:
                    object["commission_id"] = commission_id.id
                    object["commission_user_id"] = child.id
                    object["sale_id"] = order.id
                    object["commission_amount"] = order.amount_total * (
                        commission_id.fix_qty / 100
                    )
                    object["commission_rate"] = commission_id.fix_qty
                    object["reason"] = "splitting"
                    exist = com_model.create(object)
                return exist
            object["commission_id"] = commission_id.id
            object["sale_id"] = order.id
            object["commission_amount"] = commission
            object["commission_rate"] = rate
            exist = com_model.create(object)
        return exist
