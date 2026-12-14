function add_ai_button() {
    if (frappe.get_route()[1] !== "Stock Balance") return;

    let report = frappe.query_report;

    report.page.add_inner_button("Generate AI Advice", async () => {

        if (!report.data?.length) {
            frappe.msgprint("No report data available");
            return;
        }

        if (!report.columns.some(c => c.fieldname === "ai_advice")) {
            report.columns.push({
                label: "AI Advice",
                fieldname: "ai_advice",
                fieldtype: "Data",
                width: 400
            });
        }

        for (let row of report.data.slice(0, 5)) {
            if (!row.item_code) continue;

            let r = await frappe.call({
                method: "zestora_foods.ai_advice.get_advice",
                args: {
                    item: row.item_code,
                    qty: row.bal_qty
                },
                freeze: true,
                freeze_message: "Generating AI Advice..."
            });

            row.ai_advice = frappe.utils.escape_html(r.message || "");
        }

        report.render_datatable();
    });
}

frappe.router.on("change", () => {
    setTimeout(add_ai_button, 2000);
});

$(document).ready(() => {
    setTimeout(add_ai_button, 2000);
});