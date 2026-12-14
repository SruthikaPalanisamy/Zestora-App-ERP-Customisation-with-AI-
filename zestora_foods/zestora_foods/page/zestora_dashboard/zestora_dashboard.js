
frappe.pages["zestora-dashboard"].on_page_load = function (wrapper) {

    let page = frappe.ui.make_app_page({
        parent: wrapper,
        title: "Zestora Foods Dashboard",
        single_column: true
    });

    let container = $(page.body);

    container.html(`
        <style>

            .zestora-dashboard {
                padding: 20px;
            }

            .zestora-header {
                margin-bottom: 25px;
            }

            .zestora-header h2 {
                color: var(--text-color);
                font-weight: 700;
            }

            .zestora-cards {
                display: grid;
                grid-template-columns:
                    repeat(auto-fit, minmax(210px, 1fr));
                gap: 20px;
                margin-bottom: 25px;
            }

            .zestora-card {
                background: var(--card-bg, white);
                padding: 25px;
                border-radius: 12px;
                border: 1px solid var(--border-color);
                box-shadow: 0 3px 10px rgba(0,0,0,0.05);
            }

            .zestora-card h5 {
                color: var(--text-muted);
                margin-bottom: 15px;
            }

            .zestora-card h2 {
                font-size: 30px;
                font-weight: 700;
                margin: 0;
            }

            .sales-card {
                border-left: 5px solid #16a34a;
            }

            .production-card {
                border-left: 5px solid #2563eb;
            }

            .expiry-card {
                border-left: 5px solid #f59e0b;
            }

            .quality-card {
                border-left: 5px solid #dc2626;
            }

            .zestora-section {
                background: var(--card-bg, white);
                padding: 25px;
                margin-bottom: 25px;
                border-radius: 12px;
                border: 1px solid var(--border-color);
            }

            .zestora-section h4 {
                margin-bottom: 20px;
                font-weight: 600;
            }

            .zestora-table {
                width: 100%;
                border-collapse: collapse;
            }

            .zestora-table th,
            .zestora-table td {
                padding: 14px;
                text-align: left;
                border-bottom: 1px solid var(--border-color);
            }

            .zestora-table th {
                background: var(--subtle-fg, #f3f4f6);
            }

            .expiry-critical {
                color: #dc2626;
                font-weight: bold;
            }

            .expiry-warning {
                color: #d97706;
                font-weight: bold;
            }

            .expiry-normal {
                color: #16a34a;
            }

            #ai-result {
                padding: 18px;
                margin-top: 15px;
                background: var(--subtle-fg, #f3f4f6);
                border-radius: 8px;
                line-height: 1.8;
                white-space: pre-wrap;
            }

        </style>

        <div class="zestora-dashboard">

            <div class="zestora-header">
                <h2>Zestora Foods</h2>
                <p class="text-muted">
                    Manufacturing and Business Overview
                </p>
            </div>

            <div class="zestora-cards">

                <div class="zestora-card sales-card">
                    <h5>Today's Sales</h5>
                    <h2 id="total-sales">₹0</h2>
                </div>

                <div class="zestora-card production-card">
                    <h5>Pending Work Orders</h5>
                    <h2 id="pending-orders">0</h2>
                </div>

                <div class="zestora-card expiry-card">
                    <h5>Expiring Batches</h5>
                    <h2 id="expiring-batches">0</h2>
                </div>

                <div class="zestora-card quality-card">
                    <h5>Rejected Inspections Today</h5>
                    <h2 id="rejected">0</h2>
                </div>

            </div>

            <div class="zestora-section">

                <h4>Sales Trend - Last 7 Days</h4>

                <div id="sales-chart"></div>

            </div>

            <div class="zestora-section">

                <h4>Upcoming Batch Expiry - 30 Days</h4>

                <div style="overflow-x:auto">

                    <table class="zestora-table">

                        <thead>
                            <tr>
                                <th>Batch</th>
                                <th>Item</th>
                                <th>Expiry Date</th>
                                <th>Days Remaining</th>
                                <th>Status</th>
                            </tr>
                        </thead>

                        <tbody id="expiry-table"></tbody>

                    </table>

                </div>

            </div>

            <div class="zestora-section">

                <h4>AI Business Recommendations</h4>

                <button class="btn btn-primary"
                    id="generate-ai">

                    Generate AI Advice

                </button>

                <div id="ai-result">
                    Click the button to generate business advice.
                </div>

            </div>

        </div>
    `);


    // Load Dashboard Data
    function load_dashboard() {

        frappe.call({

            method:
                "zestora_foods.zestora_foods.page.zestora_dashboard.zestora_dashboard.get_dashboard_data",

            callback: function (r) {

                let data = r.message;

                if (!data) return;

                container.find("#total-sales").text(
                    "₹" + Number(data.total_sales)
                        .toLocaleString("en-IN")
                );

                container.find("#pending-orders").text(
                    data.pending_orders
                );

                container.find("#expiring-batches").text(
                    data.expiring_batches
                );

                container.find("#rejected").text(
                    data.rejected
                );


                // Sales Chart

                container.find("#sales-chart").empty();

                new frappe.Chart(
                    container.find("#sales-chart")[0],
                    {
                        data: {
                            labels: data.labels,
                            datasets: [
                                {
                                    name: "Sales (INR)",
                                    values: data.values
                                }
                            ]
                        },
                        type: "bar",
                        height: 280,
                        colors: ["#2563eb"]
                    }
                );


                // Batch Expiry Table

                let table = container.find("#expiry-table");

                table.empty();

                if (!data.batches.length) {

                    table.append(`
                        <tr>
                            <td colspan="5">
                                No upcoming batch expiries.
                            </td>
                        </tr>
                    `);
                }

                data.batches.forEach(batch => {

                    let status;
                    let color;

                    if (batch.days_left <= 7) {

                        status = "Critical";
                        color = "expiry-critical";

                    } else if (batch.days_left <= 15) {

                        status = "Warning";
                        color = "expiry-warning";

                    } else {

                        status = "Monitor";
                        color = "expiry-normal";

                    }

                    let row = $("<tr>");

                    $("<td>").text(batch.name).appendTo(row);

                    $("<td>").text(batch.item).appendTo(row);

                    $("<td>").text(batch.expiry_date).appendTo(row);

                    $("<td>").text(batch.days_left).appendTo(row);

                    $("<td>")
                        .addClass(color)
                        .text(status)
                        .appendTo(row);

                    table.append(row);

                });

            }

        });

    }


    // Generate AI Advice

    container.find("#generate-ai").on("click", function () {

        let button = $(this);

        button.prop("disabled", true);

        container.find("#ai-result").text(
            "Generating AI recommendations..."
        );

        frappe.call({

            method:
                "zestora_foods.zestora_foods.page.zestora_dashboard.zestora_dashboard.generate_ai_advice",

            callback: function (r) {

                container.find("#ai-result").text(
                    r.message || "No advice generated."
                );

            },

            error: function () {

                container.find("#ai-result").text(
                    "Unable to generate advice. Check Ollama."
                );

            },

            always: function () {

                button.prop("disabled", false);

            }

        });

    });


    // Refresh Button

    page.set_primary_action("Refresh", function () {

        load_dashboard();

        container.find("#ai-result").text(
            "Dashboard refreshed. Generate advice again."
        );

    }, "refresh");


    // Initial Loading

    load_dashboard();

};

