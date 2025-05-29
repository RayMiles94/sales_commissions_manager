/** @odoo-module **/

import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { Component } from "@odoo/owl";

export class SalesCommissionDashboard extends Component {

    static template = "bloopark.SalesCommissionDashboard";
    static props = {
        action: { Object },
        actionId: { type: Number, optional: true },
        className: String,
        globalState: { type: Object, optional: true },
        updateActionState: { type: Function, optional: true },
    }

    setup() {
        this.action = useService("action");
        this.orm = useService("orm");
    }

}

registry.category("actions").add("commission_dashboard", SalesCommissionDashboard);