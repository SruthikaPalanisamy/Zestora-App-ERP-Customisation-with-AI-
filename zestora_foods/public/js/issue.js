frappe.ui.form.on("Issue", {
    refresh(frm) {
        if (frm.is_new() ) return;
        frm.add_custom_button("Batch Trace", () => {
            frappe.db.get_value("Batch", frm.doc.custom_batch_no, "item").then((r) => {
                frappe.route_options = {
                    item_code: r.message.item,
                    batches: [frm.doc.custom_batch_no],   
                    traceability_direction: "Both",
                };
                frappe.set_route("query-report", "Serial No and Batch Traceability");
            });
        });
    },
});