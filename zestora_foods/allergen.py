import frappe

def missing_allergen(doc):
    prev = frappe.db.get_value("Job Card" , 
                {"workstation" : doc.workstation , 
                 "docstatus" : 1 ,
                 "name" : ["!=" , doc.name] } , 
                 "production_item" , 
                 order_by = "creation desc")

    if not prev:
        return None , set()
    
    return prev , get_allergen(prev) - get_allergen(doc.production_item)

def get_allergen(item):
    lst = frappe.get_all("Item Allergen" , 
        filters={"parent": item},
        pluck = "item_allergen"
    )
    if not lst:
        return set()

    return set(lst) 

def warn(doc):
    prev , allergen = missing_allergen(doc)
    if not allergen:
        return
    if allergen and not doc.custom_changeover_reference:
        frappe.throw("The previous item contain allergen .Please enter the changeover reference to proceed")

