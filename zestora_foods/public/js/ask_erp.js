function open_ask_dialog() {
    const d = new frappe.ui.Dialog({
        title: __("Ask Zestora AI"),
        fields: [
            { fieldname: "q", label: __("Your question"), fieldtype: "Small Text", reqd: 1 },
            { fieldname: "answer", fieldtype: "HTML" },
        ],
        primary_action_label: __("Ask"),
        primary_action(v) {
            d.fields_dict.answer.$wrapper.html("<i>Thinking...</i>");
            frappe.call({
                method: "zestora_foods.api.ask_erp",
                args: { question: v.q },
                callback(r) {
                    d.fields_dict.answer.$wrapper.html(
                        `<div style="padding:10px;background:#f6f6f6;border-radius:6px;white-space:pre-line">
                         ${frappe.utils.escape_html(r.message || "")}</div>`);
                },
            });
        },
    });
    d.show();
}

frappe.listview_settings["Batch"] = {
    onload(listview) {
        listview.page.add_inner_button(__("Ask AI"), open_ask_dialog);
    },
};