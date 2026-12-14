import frappe
from frappe.utils import today,date_diff

def send_reminders():
    window = 30
    records = frappe.get_all(
        "Food Compliance Record",
        fields=["name", "document_type", "document_number", "facility",
                "due_date", "responsible_user", "reminder_days", "last_reminded_for"],
    )
    for r in records:
            days_left = date_diff(r.due_date, today())
            if days_left > r.reminder_days:
                continue
            if r.last_reminded_for == today():
                continue                     

            subject = f"Renewal Remainder for {r.document_type}"
            message = f"For the {r.document_type} {r.document_number} in  {r.facility} is due on {r.due_date}. Please renew it."

            frappe.sendmail(
                recipients=[r.responsible_user],
                subject=subject,
                message= message
            )

            frappe.db.set_value("Food Compliance Record", r.name,"last_reminded_for", r.due_date)
            frappe.db.commit()


def check(doc):
     if  doc.due_date < today():
        frappe.throw("Due date should be greater than today")
     if not doc.reminder_days:
          frappe.throw("Please enter the Remainder days")
     if  doc.reminder_days < 2:
          frappe.throw("Remainder days should be greater than 2")
     if doc.reminder_days > 30:
          frappe.throw("Remainder days should be less than 30")

