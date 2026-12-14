
import frappe
from frappe import _
from frappe.utils import flt


def execute(filters=None):
    filters = frappe._dict(filters or {})
    if not (filters.company and filters.from_date and filters.to_date):
        frappe.throw(_("Company, From Date and To Date are required."))
    return get_columns(), get_data(filters)


def get_columns():
    return [
        {"label": _("Purchase Invoice"), "fieldname": "purchase_invoice", "fieldtype": "Link", "options": "Purchase Invoice", "width": 150},
        {"label": _("Supplier"), "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 150},
        {"label": _("Item"), "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 140},
        {"label": _("Issue"), "fieldname": "issue", "fieldtype": "Data", "width": 170},
        {"label": _("Billed Qty"), "fieldname": "billed_qty", "fieldtype": "Float", "width": 90},
        {"label": _("Accepted Qty"), "fieldname": "accepted_qty", "fieldtype": "Float", "width": 100},
        {"label": _("Excess Qty"), "fieldname": "excess_qty", "fieldtype": "Float", "width": 90},
        {"label": _("Short Qty"), "fieldname": "short_qty", "fieldtype": "Float", "width": 90},
        {"label": _("PO Rate"), "fieldname": "po_rate", "fieldtype": "Currency", "width": 90},
        {"label": _("Invoice Rate"), "fieldname": "invoice_rate", "fieldtype": "Currency", "width": 100},
        {"label": _("Billed Amount"), "fieldname": "billed_amount", "fieldtype": "Currency", "width": 120},
        {"label": _("Expected Amount"), "fieldname": "expected_amount", "fieldtype": "Currency", "width": 130},
        {"label": _("Excess Value (before tax)"), "fieldname": "excess_value", "fieldtype": "Currency", "width": 160},
        {"label": _("Rate Difference Value"), "fieldname": "rate_diff_value", "fieldtype": "Currency", "width": 150},
        {"label": _("Total Overbilled"), "fieldname": "total_overbilled", "fieldtype": "Currency", "width": 130},
        {"label": _("Purchase Receipt"), "fieldname": "purchase_receipt", "fieldtype": "Link", "options": "Purchase Receipt", "width": 150},
        {"label": _("Purchase Order"), "fieldname": "purchase_order", "fieldtype": "Link", "options": "Purchase Order", "width": 150},
    ]


def get_data(filters):
    supplier_condition = " AND pi.supplier = %(supplier)s" if filters.get("supplier") else ""

    status = filters.get("status") or "Draft"
    docstatus_condition = {
        "Draft": "pi.docstatus = 0",
        "Submitted": "pi.docstatus = 1",
        "Both": "pi.docstatus < 2",
    }.get(status, "pi.docstatus = 0")

    rows = frappe.db.sql(
        f"""
        SELECT pi.name AS purchase_invoice, pi.supplier,
               pii.item_code, pii.qty AS billed_qty, pii.rate AS invoice_rate,
               pii.conversion_factor AS inv_cf,
               pii.purchase_receipt, pii.purchase_order,
               pri.stock_qty AS receipt_stock_qty,
               poi.rate AS po_rate, poi.conversion_factor AS po_cf
        FROM `tabPurchase Invoice` pi
        JOIN `tabPurchase Invoice Item` pii ON pii.parent = pi.name
        LEFT JOIN `tabPurchase Receipt Item` pri ON pri.name = pii.pr_detail
        LEFT JOIN `tabPurchase Order Item` poi ON poi.name = pii.po_detail
        WHERE {docstatus_condition}
          AND pi.company = %(company)s
          AND pi.posting_date BETWEEN %(from_date)s AND %(to_date)s
          {supplier_condition}
        ORDER BY pi.posting_date, pi.name
        """,
        filters,
        as_dict=True,
    )

    data = []
    for r in rows:
        cf = flt(r.inv_cf) or 1
        billed = flt(r.billed_qty)
        invoice_rate = flt(r.invoice_rate)
        issues = []

        # Quantity check: only when the line is linked to a receipt line
        accepted, diff = None, 0
        if r.receipt_stock_qty is not None:
            accepted = flt(r.receipt_stock_qty) / cf      # accepted qty in invoice UOM
            diff = billed - accepted                       # + excess, - short
            if diff > 0.0001:
                issues.append("Excess qty")
            elif diff < -0.0001:
                issues.append("Short qty")

        # Rate check: only when the line is linked to a PO line (same UOM basis)
        po_rate = None
        if r.po_rate is not None:
            po_rate = flt(r.po_rate) / (flt(r.po_cf) or 1) * cf
            if invoice_rate > po_rate + 0.0001:
                issues.append("Rate above PO")

        if not issues:
            continue

        excess = max(diff, 0)
        short = max(-diff, 0)

        # Amount checks (before tax)
        basis_qty = accepted if accepted is not None else billed
        billed_amount = billed * invoice_rate
        expected_amount = basis_qty * po_rate if po_rate is not None else None
        rate_diff_value = (
            max(invoice_rate - po_rate, 0) * basis_qty if po_rate is not None else 0
        )
        if expected_amount is not None:
            total_overbilled = max(billed_amount - expected_amount, 0)
        else:
            total_overbilled = excess * invoice_rate

        data.append({
            "purchase_invoice": r.purchase_invoice,
            "supplier": r.supplier,
            "item_code": r.item_code,
            "issue": ", ".join(issues),
            "billed_qty": billed,
            "accepted_qty": accepted,
            "excess_qty": excess,
            "short_qty": short,
            "po_rate": po_rate,
            "invoice_rate": invoice_rate,
            "billed_amount": billed_amount,
            "expected_amount": expected_amount,
            "excess_value": excess * invoice_rate,
            "rate_diff_value": rate_diff_value,
            "total_overbilled": total_overbilled,
            "purchase_receipt": r.purchase_receipt,
            "purchase_order": r.purchase_order,
        })

    if not data:
        frappe.msgprint(_("No mismatches found."), alert=True)
    return data