
import frappe
import requests

from frappe.utils import today, add_days, date_diff


@frappe.whitelist()
def get_dashboard_data():

    frappe.only_for("System Manager")

    # 1. Today's Sales
    invoices = frappe.get_all(
        "Sales Invoice",
        filters={
            "docstatus": 1,
            "posting_date": today()
        },
        fields=["base_grand_total"]
    )

    total_sales = sum(
        row.base_grand_total or 0 for row in invoices
    )

    # 2. Pending Work Orders
    pending_orders = frappe.db.count(
        "Work Order",
        {
            "docstatus": 1,
            "status": ["in", ["Not Started", "In Process"]]
        }
    )

    # 3. Expiring Batches within 30 days
    batches = frappe.get_all(
        "Batch",
        filters={
            "expiry_date": [
                "between",
                [today(), add_days(today(), 30)]
            ],
            "disabled": 0
        },
        fields=["name", "item", "expiry_date"],
        order_by="expiry_date asc"
    )

    for batch in batches:
        batch["days_left"] = date_diff(
            batch.expiry_date, today()
        )

    # 4. Today's Rejected Quality Inspections
    rejected = frappe.db.count(
        "Quality Inspection",
        {
            "docstatus": 1,
            "status": "Rejected",
            "report_date": today()
        }
    )

    # 5. Sales Chart - Last 7 Days
    labels = []
    values = []

    for i in range(6, -1, -1):

        date = add_days(today(), -i)

        sales = frappe.get_all(
            "Sales Invoice",
            filters={
                "docstatus": 1,
                "posting_date": date
            },
            fields=["base_grand_total"]
        )

        labels.append(str(date))

        values.append(
            sum(row.base_grand_total or 0 for row in sales)
        )

    return {
        "total_sales": total_sales,
        "pending_orders": pending_orders,
        "expiring_batches": len(batches),
        "rejected": rejected,
        "batches": batches,
        "labels": labels,
        "values": values
    }


@frappe.whitelist()
def generate_ai_advice():

    frappe.only_for("System Manager")

    data = get_dashboard_data()

    prompt = f"""
    You are a business analyst for Zestora Foods,
    a snacks manufacturing company.

    Today's sales: {data['total_sales']} INR
    Pending work orders: {data['pending_orders']}
    Batches expiring within 30 days: {data['expiring_batches']}
    Today's rejected inspections: {data['rejected']}

    Give 3 short actionable business recommendations.

    Do not invent demand, sales targets or expiry dates.
    Do not recommend selling expired or rejected food.
    """

    response = requests.post(
        frappe.conf.ollama_url + "/api/generate",
        json={
            "model": "qwen2.5:3b",
            "prompt": prompt,
            "stream": False,
            "keep_alive": "10m",
            "options": {
                "num_predict": 200,
                "num_ctx": 2048,
                "temperature": 0.2
            }
        },
        timeout=120
    )

    response.raise_for_status()

    return response.json()["response"]
 
