/** @odoo-module **/

import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { Component, onWillStart, useEffect, useRef, useState } from "@odoo/owl";
import { loadBundle } from "@web/core/assets";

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
        this.state = useState({
            start: false,
            end: false,
            commission_type: false,
            teams: [],
            regions: [],
            sales_count: 0,
            commission_count: 0,
            commission_revenue: 0
        });
        onWillStart(async () => {
            await loadBundle("web.chartjs_lib");

            let data = await this.orm.call('app.commission.dashboard',
                'load_data', [[]]);
            console.log(data);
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
        this.state.start = value;
    }

    onChangeEndDate(value) {
        this.state.end = value;
    }

    onChangecommissionType(value) {
        this.state.commission_type = value;
    }

    Addmore() {
        let config = {
            type: 'bar',
            data: {
                labels: ['Red', 'Blue', 'Yellow', 'Green', 'Purple', 'Orange'],
                datasets: [{
                    label: '# of Votes',
                    data: this.getSixRandomInts(),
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
        const DATA_COUNT = 5;
        const NUMBER_CFG = { count: DATA_COUNT, min: 0, max: 100 };
        let config2 = {
            type: 'doughnut',
            data: {
                labels: ['Red', 'Orange', 'Yellow', 'Green', 'Blue'],
                datasets: [
                    {
                        label: 'Dataset 1',
                        data: Utils.numbers(NUMBER_CFG),
                        backgroundColor: Object.values(Utils.CHART_COLORS),
                    }
                ]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'top',
                    },
                    title: {
                        display: true,
                        text: 'Chart.js Doughnut Chart'
                    }
                }
            },
        };
        if (this.chart) {
            this.chart.destroy();
        }
        if (this.chart1) {
            this.chart1.destroy();
        }
        this.chart = new Chart(this.canvasRef.el, config);
        this.chart1 = new Chart(this.canvasRef1.el, config2);
    }

}

registry.category("actions").add("commission_dashboard", SalesCommissionDashboard);
