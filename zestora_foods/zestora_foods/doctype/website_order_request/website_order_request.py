import frappe
from frappe.model.document import Document
from frappe.utils import flt, getdate


class WebsiteOrderRequest(Document):

    def validate(self):
        self.validate_delivery_date()
        self.calculate_total()

    def validate_delivery_date(self):
        if getdate(self.delivery_date) < getdate(self.order_date):
            frappe.throw("Delivery Date cannot be before Order Date")

    def calculate_total(self):

        self.total_qty = 0
        self.total_amount = 0

        for row in self.items:

            if flt(row.qty) <= 0:
                frappe.throw(f"Row {row.idx}: Quantity must be greater than zero")

            item = frappe.db.get_value(
                "Item",
                row.item_code,
                ["item_name", "disabled", "is_sales_item"],
                as_dict=True
            )

            if not item or item.disabled or not item.is_sales_item:
                frappe.throw(f"Row {row.idx}: Invalid sales item")

            row.item_name = item.item_name

            rate = frappe.db.get_value(
                "Item Price",
                {
                    "item_code": row.item_code,
                    "price_list": "Standard Selling"
                },
                "price_list_rate"
            )

            if rate is None:
                frappe.throw(f"Price not configured for {row.item_code}")

            row.rate = rate
            row.amount = flt(row.qty) * flt(row.rate)

            self.total_qty += row.qty
            self.total_amount += row.amount
    def on_submit(self):

        if self.workflow_state != "Approved":
            frappe.throw("Order request must be approved")

        if self.sales_order:
            return

        so = frappe.new_doc("Sales Order")

        so.customer = self.customer
        so.transaction_date = frappe.utils.today()
        so.delivery_date = self.delivery_date

        for row in self.items:

            so.append("items", {
                "item_code": row.item_code,
                "qty": row.qty,
                "delivery_date": self.delivery_date
            })

        so.set_missing_values()

        so.insert()

        self.db_set("sales_order", so.name)

        frappe.msgprint(
            f"Sales Order {so.name} created successfully"
        )


		