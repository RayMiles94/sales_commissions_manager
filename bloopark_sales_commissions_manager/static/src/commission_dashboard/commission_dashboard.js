/** @odoo-module **/

import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { Component, onWillStart, useEffect, useRef, useState } from "@odoo/owl";
import { loadBundle } from "@web/core/assets";
import { _t } from "@web/core/l10n/translation";
import { WarningDialog } from "@web/core/errors/error_dialogs";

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
        this.chart = null;
        this.chart1 = null;
        this.canvasRef = useRef("canvas");
        this.canvasRef1 = useRef("canvas1");
        this.dialogService = useService("dialog");
        this.state = useState({
            filter: {
                start: false,
                end: false,
                role_type: 'Data Type',
                data_type: false,
            },
            datalist: [],
            teams: [],
            team_leaders: [],
            regions: [],
            sales_count: 0,
            commission_count: 0,
            commission_revenue: 0
        });
        onWillStart(async () => {
            await loadBundle("web.chartjs_lib");
            try {
                let data = await this.orm.call('app.commission.dashboard', 'load_data', [[]]);
                console.log(data);
                if (data.total_sales_count) {
                    this.state.sales_count = data.total_sales_count;
                }
                if (data.total_commissions) {
                    this.state.commission_count = data.total_commissions;
                }
                if (data.revenue) {
                    this.state.commission_revenue = data.revenue;
                }
                if (data.teams) {
                    this.state.teams = data.teams;
                }
                if (data.team_leaders) {
                    this.state.team_leaders = data.team_leaders;
                }
                if (data.regions) {
                    this.state.regions = data.regions;
                }
                console.log(this.state)
            }
            catch (error) {
                console.log(error);
            }
        });

        useEffect(() => {
            this.renderChart();
            return () => {
                if (this.chart) {
                    this.chart.destroy();
                }
                if (this.chart1) {
                    this.chart1.destroy();
                }
            };
        });
    }

    renderChart() {
        let config = {
            type: 'bar',
            data: {
                labels: ['Red', 'Blue', 'Yellow', 'Green', 'Purple', 'Orange'],
                datasets: [{
                    label: '# of Votes',
                    data: [12, 19, 3, 5, 2, 3],
                    borderWidth: 1
                }]
            },
            options: {
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        }
        let config2 = {
            type: 'line',
            data: {
                labels: ['January', 'February', 'March', 'April', 'May', 'June'],
                datasets: [{
                    label: 'Sales Commission',
                    data: [120, 190, 300, 250, 400, 320],
                    borderColor: 'rgba(75, 192, 192, 1)',
                    backgroundColor: 'rgba(75, 192, 192, 0.2)',
                    tension: 0.4, // Smooth curves
                    fill: true
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'top'
                    },
                    title: {
                        display: true,
                        text: 'Monthly Commission Trend'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        }
        this.chart = new Chart(this.canvasRef.el, config);
        this.chart1 = new Chart(this.canvasRef1.el, config2);
    }

    getSixRandomInts() {
        const result = [];
        for (let i = 0; i < 6; i++) {
            const randomInt = Math.floor(Math.random() * 55) + 1;
            result.push(randomInt);
        }
        return result;
    }

    onChangeStartDate(value) {
        this.state.filter.start = value;
    }

    onChangeEndDate(value) {
        this.state.filter.end = value;
    }

    onChangeDataType(value) {
        this.state.filter.data_type = value;
    }


    onChangeType(value) {
        this.state.role_type = value;
        let { teams, team_leaders, regions } = this.state;
        switch (value) {
            case "Teams":
                this.state.datalist = teams;
                break;
            case "Team Leader":
                this.state.datalist = team_leaders;
                break;
            case "Regions":
                this.state.datalist = regions;
                break;
            default:
                this.state.datalist = [];
        }
    }


    UpdateDashboard() {
        let { start, end } = this.state.filter;
        const startDate = new Date(start);
        const endDate = new Date(end);

        if (startDate > endDate) {
            return this.dialogService.add(WarningDialog, {
                title: _t("Invalid Date Range"),
                message: _t("Start date cannot be after end date."),
            });
        }
    }

}

registry.category("actions").add("commission_dashboard", SalesCommissionDashboard);
