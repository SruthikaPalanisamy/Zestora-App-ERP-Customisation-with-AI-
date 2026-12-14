import frappe
from frappe.utils import today, add_days

window = 30
ROLES = ["Stock Manager"]


def batch_expiry():
    batches = frappe.get_all(
        "Batch",
        filters={
            "expiry_date": ["between", [today(), add_days(today(), 30)]],
            "batch_qty": [">", 0],
        },
        fields=["name", "item", "expiry_date", "batch_qty"],
    )
    recipients = get_recipients()
    print(batches)
    print(recipients)
    if not batches or not recipients:
        return

    message = ""

    for b in batches:
        message += "Batch: " + b.name
        message += ", Item: " + b.item
        message += ", Expiry Date: " + str(b.expiry_date)
        message += ", Qty: " +  str(b.batch_qty)
        message += "<br>"
    frappe.sendmail(recipients=recipients, 
                    subject="Batch Expiry", 
                    message=message ,now=True,)


def get_recipients():
    return frappe.get_all(
        "User",
        filters=[
            ["Has Role", "role", "in", ROLES],
                            ],
        pluck="email",
    )