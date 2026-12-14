import frappe

LOSS_THRESHOLD = 4  
def find_loss(doc):
    i = doc.custom_input_weight or 0
    o = doc.custom_output_weight or 0
    diff = round((i - o)/i * 100, 2)
    doc.custom_process_loss = diff

def check_loss(doc, method=None):
    if doc.purpose != "Manufacture":
        return

    if custom_process_loss > LOSS_THRESHOLD and not doc.custom_reason_for_loss:
        frappe.msgprint("Process loss is above 4 percent, enter the reason")
        if not (doc.custom_loss_reason or "").strip():
            frappe.throw("Loss Reason is required when process loss is above")

