import frappe
import requests

@frappe.whitelist()
def get_advice(item, qty):
    frappe.only_for("System Manager")

    response = requests.post(
        frappe.conf.ollama_url + "/api/generate",
        json={
            "model": "qwen2.5:3b",
            "prompt": f"Item: {item}, Stock: {qty}. Give one short inventory advice without assuming demand or expiry.",
            "stream": False,
            "keep_alive": "10m",
            "options": {
                "num_predict": 50,
                "num_ctx": 2048
            }
        },
        timeout=120
    )

    response.raise_for_status()
    return response.json()["response"]

