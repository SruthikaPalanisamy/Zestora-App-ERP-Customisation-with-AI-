frappe.ui.form.on("Delivery Note", {
    refresh(frm) {
        frm.add_custom_button(__("Gift Label"), () => {

            frappe.new_doc("Gift Label",
                 { delivery_note: frm.doc.name }
                );
        });
    },
});