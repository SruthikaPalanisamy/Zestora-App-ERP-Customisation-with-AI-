// Copyright (c) 2026, Sruthika and contributors
// For license information, please see license.txt

// frappe.ui.form.on("Website Order Request", {
// 	refresh(frm) {

// 	},
// });

frappe.ui.form.on("Website Order Item", {

    item_code(frm, cdt, cdn) {

        let row = locals[cdt][cdn];

        if (!row.item_code) {
            return;
        }

        frappe.db.get_value(
            "Item Price",
            {
                item_code: row.item_code,
                price_list: "Standard Selling"
            },
            "price_list_rate"
        ).then(r => {

            if (r.message && r.message.price_list_rate != null) {

                frappe.model.set_value(
                    cdt,
                    cdn,
                    "rate",
                    r.message.price_list_rate
                );
            } else {
                frappe.model.set_value(cdt, cdn, "rate", 0);
                frappe.msgprint("Item Price not configured");
            }
        });
    },

    qty(frm, cdt, cdn) {
        calculate_amount(frm, cdt, cdn);
    },

    rate(frm, cdt, cdn) {
        calculate_amount(frm, cdt, cdn);
    },

    items_remove(frm) {
        calculate_total(frm);
    }
});


function calculate_amount(frm, cdt, cdn) {

    let row = locals[cdt][cdn];

    frappe.model.set_value(
        cdt,
        cdn,
        "amount",
        flt(row.qty) * flt(row.rate)
    );

    calculate_total(frm);
}


function calculate_total(frm) {

    let total_qty = 0;
    let total_amount = 0;

    frm.doc.items.forEach(row => {

        total_qty += flt(row.qty);
        total_amount += flt(row.qty) * flt(row.rate);

    });

    frm.set_value("total_qty", total_qty);
    frm.set_value("total_amount", total_amount);
}