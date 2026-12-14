// Copyright (c) 2026, Sruthika and contributors
// For license information, please see license.txt

// Copyright (c) 2026, Sruthika P and contributors
// For license information, please see license.txt

frappe.query_reports["Purchase Invoice Mismatch Report"] = {
    filters: [
        {
            fieldname: "company",
            label: __("Company"),
            fieldtype: "Link",
            options: "Company",
            default: frappe.defaults.get_user_default("Company") || frappe.defaults.get_global_default("company"),
            reqd: 1,
        },
        {
            fieldname: "from_date",
            label: __("From Date"),
            fieldtype: "Date",
            default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
            reqd: 1,
        },
        {
            fieldname: "to_date",
            label: __("To Date"),
            fieldtype: "Date",
            default: frappe.datetime.get_today(),
            reqd: 1,
        },
        {
            fieldname: "supplier",
            label: __("Supplier"),
            fieldtype: "Link",
            options: "Supplier",
        },
		{
    fieldname: "status",
    label: __("Invoice Status"),
    fieldtype: "Select",
    options: ["Draft", "Submitted", "Both"],
    default: "Draft",
},
    ],
};