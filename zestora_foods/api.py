import json
import re
import frappe
from frappe import _

from frappe.utils import today, add_days, flt , date_diff,now_datetime
import requests

# Identify logged-in customer
def get_customer():

    customer = frappe.db.get_value(
        "Customer",
        {
            "custom_portal_user": frappe.session.user,
            "disabled": 0
        },
        "name"
    )

    if not customer:
        frappe.throw(
            "Customer account not found",
            frappe.PermissionError
        )

    return customer


# Fetch products
@frappe.whitelist(methods=["GET"])
def get_products():

    get_customer()

    items = frappe.get_all(
        "Item",
        filters={
            "disabled": 0,
            "is_sales_item": 1
        },
        fields=[
            "item_code",
            "item_name",
            "item_group",
            "image",
            "stock_uom"
        ]
    )

    products = []

    for item in items:

        rate = frappe.db.get_value(
            "Item Price",
            {
                "item_code": item.item_code,
                "price_list": "Standard Selling"
            },
            "price_list_rate"
        )

        if rate is not None:
            item["rate"] = rate
            products.append(item)

    return products


# Create website order request
@frappe.whitelist(methods=["POST"])
def place_order(items, delivery_date=None):

    customer = get_customer()

    items = frappe.parse_json(items)

    if not isinstance(items, list) or not items:
        frappe.throw("Please select at least one item")

    doc = frappe.new_doc("Website Order Request")

    doc.customer = customer
    doc.order_date = today()
    doc.delivery_date = delivery_date or add_days(today(), 3)
    doc.workflow_state = "Pending Approval"

    for item in items:

        qty = flt(item.get("qty"))

        if qty <= 0 or qty > 10000:
            frappe.throw("Invalid quantity")

        doc.append("items", {
            "item_code": item.get("item_code"),
            "qty": qty
        })

    doc.insert(ignore_permissions=True)

    return {
        "order_id": doc.name,
        "status": doc.workflow_state,
        "total_amount": doc.total_amount
    }


# Fetch customer order history
@frappe.whitelist(methods=["GET"])
def get_my_orders():

    customer = get_customer()

    return frappe.get_all(
        "Website Order Request",
        filters={"customer": customer},
        fields=[
            "name",
            "order_date",
            "delivery_date",
            "total_qty",
            "total_amount",
            "workflow_state",
            "sales_order"
        ],
        order_by="creation desc"
    )


@frappe.whitelist(methods=["GET"])
def get_csrf_token():
    return frappe.sessions.get_csrf_token()



def tool_stock(item_code=None, warehouse=None):
    from erpnext.stock.utils import get_stock_balance
    filters = {}
    if item_code: filters["item_code"] = ["like", f"%{item_code}%"]
    if warehouse: filters["warehouse"] = ["like", f"%{warehouse}%"]
    return frappe.get_list("Bin", filters=filters,
        fields=["item_code", "warehouse", "actual_qty", "projected_qty"],
        order_by="actual_qty desc", limit=20)

def tool_expiring(days=30):
    return get_expiring_batches()[:20]       # reuses your CUS-04 function

def tool_complaints(item_code=None):
    return count_complaints_by_item(item_code)   # see helper below

def tool_open_orders(customer=None):
    filters = {"docstatus": 1, "status": ["in", ["To Deliver and Bill", "To Deliver"]]}
    if customer: filters["customer"] = ["like", f"%{customer}%"]
    return frappe.get_list("Sales Order", filters=filters,
        fields=["name", "customer", "transaction_date", "grand_total"], limit=20)

def tool_compliance_due(days=60):
    return frappe.get_list("Food Compliance Record",
        filters={"due_date": ["<=", add_days(today(), int(days))]},
        fields=["name", "document_type", "document_number", "due_date", "responsible_user"],
        order_by="due_date", limit=20)

def tool_recipe_requests():
    return frappe.get_list("Recipe Change Request",
        fields=["name", "item", "complaint_count", "workflow_state"], limit=20)

def count_complaints_by_item(item_code=None):
    cond = "AND b.item = %(item)s" if item_code else ""
    return frappe.db.sql(f"""
        SELECT b.item, COUNT(*) AS complaints FROM `tabIssue` i
        JOIN `tabBatch` b ON b.name = i.custom_batch_no
        WHERE i.custom_verified = 1 {cond} GROUP BY b.item
        ORDER BY complaints DESC LIMIT 20""", {"item": item_code}, as_dict=True)

TOOLS = {
    "stock":            (tool_stock,           "Current stock by item/warehouse. args: item_code, warehouse (optional)"),
    "expiring":         (tool_expiring,        "Batches with stock expiring soon. no args"),
    "complaints":       (tool_complaints,      "Verified complaint counts per item. args: item_code (optional)"),
    "open_orders":      (tool_open_orders,     "Open sales orders. args: customer (optional)"),
    "compliance_due":   (tool_compliance_due,  "Licences/certificates due soon. args: days (optional)"),
    "recipe_requests":  (tool_recipe_requests, "Recipe change requests and their state. no args"),
}


EXPIRY_WINDOW_DAYS = 30   # use 10000 only for testing
ALERT_ROLES = ["Stock Manager", "Sales Manager"]


def get_recipients():
    users = frappe.get_all(
        "Has Role",
        filters={
            "role": ["in", ALERT_ROLES],
            "parenttype": "User",
        },
        pluck="parent",
        distinct=True,
    )
    if not users:
        return []
    return frappe.get_all(
        "User",
        filters={"name": ["in", users], "enabled": 1, "user_type": "System User"},
        pluck="email",
    )


def get_expiring_batches():
    """Batches with positive stock expiring within the window, per warehouse."""
    from erpnext.stock.doctype.batch.batch import get_batch_qty

    batches = frappe.get_all(
        "Batch",
        filters={
            "expiry_date": ["between", [today(), add_days(today(), EXPIRY_WINDOW_DAYS)]],
        },
        fields=["name", "item", "expiry_date"],
    )

    rows = []
    for b in batches:
        stock_list = get_batch_qty(b.name) or []
        for stock in stock_list:
            if flt(stock.get("qty")) > 0:
                rows.append(frappe._dict(
                    batch=b.name,
                    item_code=b.item,
                    expiry_date=b.expiry_date,
                    warehouse=stock.get("warehouse"),
                    qty=flt(stock.get("qty")),
                ))
    return rows


def already_alerted(batch, expiry_date):
    return frappe.db.exists(
        "Expiry Alert Log", {"batch": batch, "expiry_date": expiry_date}
    )


def send_expiry_alerts():
    """Daily scheduler job."""
    try:
        # Filter once, so the email and the log always use the same rows
        rows = [
            r for r in get_expiring_batches()
            if r.get("batch") and not already_alerted(r.batch, r.expiry_date)
        ]
        if not rows:
            return

        recipients = get_recipients()
        if not recipients:
            frappe.log_error("No recipients for expiry alert", "Expiry Alert")
            return

        for r in rows:
            r["days_left"] = date_diff(r.expiry_date, today())

        # Render the Email Template
        template = frappe.get_doc("Email Template", "Expiry Alert")
        mail = template.get_formatted_email({
            "rows": rows,
            "count": len(rows),
            "days": EXPIRY_WINDOW_DAYS,
        })

        # Send first. If this fails, nothing is logged and the next run retries.
        frappe.sendmail(
            recipients=recipients,
            subject=mail["subject"],
            message=mail["message"],
            now=True,
        )

        # Log only after a successful send (one log per batch + expiry date)
        pairs = {(r.batch, r.expiry_date) for r in rows}
        for batch, expiry in pairs:
            frappe.get_doc({
                "doctype": "Expiry Alert Log",
                "batch": batch,
                "expiry_date": expiry,
                "alerted_on": now_datetime(),
                "recipients": ", ".join(recipients),
            }).insert(ignore_permissions=True)
        frappe.db.commit()

    except Exception:
        frappe.log_error(frappe.get_traceback(), "Expiry Alert Failed")



@frappe.whitelist()
def ask_erp(question):
    question = (question or "").strip()[:300]
    if not question:
        frappe.throw(_("Type a question."))

    menu = "\n".join(f"- {k}: {v[1]}" for k, v in TOOLS.items())

    # Call 1: choose the tool
    plan = ask_ai(
        "Pick the single best tool for the question. Reply ONLY with JSON like "
        '{"tool": "stock", "args": {"item_code": "chips"}}. '
        'If none fits reply {"tool": null}.\nTools:\n' + menu + "\nQuestion: " + question)
    try:
        m = re.search(r"\{.*\}", plan, re.S)
        plan = json.loads(m.group(0)) if m else {}
    except Exception:
        return _("Sorry, I could not understand that question.")

    tool = TOOLS.get(plan.get("tool"))
    if not tool:
        return _("I can answer about stock, expiry, complaints, open orders, licences and recipe requests.")

    args = {k: v for k, v in (plan.get("args") or {}).items()
            if k in tool[0].__code__.co_varnames[:tool[0].__code__.co_argcount]}
    try:
        rows = tool[0](**args)
    except Exception:
        frappe.log_error(frappe.get_traceback(), "ask_erp tool failed")
        return _("I could not fetch that data.")

    # Call 2: explain the result
    return ask_ai(
        "Answer the question in 2-4 short sentences using ONLY this data. "
        "If the data is empty say so. Do not invent numbers.\n"
        f"Question: {question}\nData: {json.dumps(rows, default=str)[:6000]}")




def ask_ai(prompt, system="You are a helpful assistant for a snacks manufacturer."):
    key = frappe.get_single("Zestora Settings").get_password("ai_api_key")
    if not key:
        frappe.throw(_("AI API key is not set in Zestora Settings."))
    r = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": "Bearer " + key,
                 "Content-Type": "application/json"},
        json={
            "model": "openai/gpt-oss-20b",
            "temperature": 0,
            "max_tokens": 1000,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        },
        timeout=30,
    )
    if not r.ok:
        frappe.throw(f"AI error {r.status_code}: {r.text[:300]}")
    return r.json()["choices"][0]["message"]["content"] or ""