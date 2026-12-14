import frappe
from frappe.utils import today,add_days

thresold = 5
window = 30


def count_complaints(item):
    since = add_days(today(), -30)

    batches = frappe.get_all(
        "Batch",
        filters={"item": item},
        pluck="name"
    )

    if not batches:
        return 0

    complaints = frappe.db.count(
        "Issue",
        {
            "custom_batch": ["in", batches],
            "custom_defect_category": "Recipe-related",
            "creation": [">=", since]
        }
    )

    return complaints



def create_recipe_request(item, count):

    current_bom = frappe.db.get_value("Item", item, "default_bom")

    doc = frappe.get_doc({
        "doctype": "Recipe Change Request",
        "item": item,
        "complaint_count": count,
        "window_days": window,
        "current_bom": current_bom,
    })
    doc.insert(ignore_permissions=True)
    return doc 


def revise_bom(doc , method=None):

    if not doc.get("custom_batch"):
        return
    if doc.get("custom_defect_category") != "Recipe-related":
        return
    item = frappe.db.get_value("Batch", doc.custom_batch, "item")

    if not item:
        return
    count = count_complaints(item)
    if count >= thresold:
        create_recipe_request(item, count)    

