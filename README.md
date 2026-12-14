# Zestora Foods – ERPNext Customisation

## About Zestora Foods

Zestora Foods is a South Indian food manufacturing company specialising in traditional snacks and savouries.

This project focuses on implementing and customising ERPNext to meet the company's business requirements across manufacturing, inventory management, quality control, food safety, regulatory compliance and customer service.

## Implemented Customisations

### 1. Allergen Management

Ensures food safety by preventing allergen cross-contamination during manufacturing through Job Card validation.

- Added custom fields in the Item DocType to maintain allergen information.
- Implemented validation in the Job Card to check whether the previous production on the same line involved allergens.
- Integrated the validation through document events in `hooks.py`.

**Implementation:** `allergen.py`

### 2. BOM Complaint Revision Management

Initiates recipe revision by automatically creating a Recipe Change Request based on recurring customer complaints.

- Tracks recipe-related complaints through the Issue DocType.
- Automatically creates a Recipe Change Request when the complaint threshold reaches five.
- Implements a workflow covering Draft, Investigation, Trial, Acceptance and Activation.
- Enables the Manufacturing Manager to provide a revised BOM and the Quality Manager to evaluate and approve the recipe.

**Implementation:** `complaint.py`

### 3. Batch Expiry Notification

Reduces stock wastage by providing early notifications about upcoming batch expiries.

- Identifies batches approaching expiry within 30 days.
- Automatically sends email notifications to the Stock Manager.
- Executes periodic checks using a cron-based scheduler configured in `hooks.py`.

**Implementation:** `batch.py`

### 4. FSSAI Compliance and Renewal Reminder

Helps the company maintain valid food safety licences and compliance documents.

- Created a custom DocType named Food Compliance Reminder.
- Maintains compliance document details and renewal due dates.
- Automatically sends email reminders when a document enters its configured renewal window.
- Uses scheduled events configured in `hooks.py`.

**Implementation:** `remainder.py`

### 5. Production Process Loss Monitoring

Monitors manufacturing efficiency and identifies excessive material loss.

- Added custom fields in the Stock Entry DocType to capture input weight, output weight and process loss.
- Automatically calculates the process loss percentage.
- Makes the Loss Reason field mandatory when process loss exceeds 4%.

**Implementation:** `process_loss.py`

### 6. Customised Gift Label Generation

Supports personalised packaging for birthday return gifts, festival hampers and special customer orders.

- Added a custom Gift Label button in the Delivery Note.
- Created a custom Gift Label DocType to maintain personalised label information.
- Designed a custom Print Format to generate printable gift labels.
- Implemented client-side functionality using JavaScript.

**Implementation:** `public/js/gift_label.js`, Custom DocType and Print Format.

### 7. Purchase Invoice Mismatch Report

Helps the purchasing and accounts departments identify discrepancies in purchase invoices.

- Developed a custom Script Report to identify purchase invoice mismatches.
- Implemented backend report logic using Python.
- Used JavaScript to configure report filters and client-side functionality.
- Supports verification of purchasing transactions and identification of discrepancies.

**Implementation:** Purchase Invoice Mismatch Report – Python and JavaScript files.

### 8. AI-Powered Report Suggestions using Ollama

Integrates Artificial Intelligence into ERPNext reports to provide business insights and actionable suggestions.

- Integrated Ollama as a locally hosted Large Language Model.
- Used the Qwen 2.5 model to generate AI-based recommendations.
- Added report-level functionality to generate AI suggestions based on report data.
- Implemented backend API communication between Frappe and Ollama.
- Registered JavaScript through `hooks.py` to extend report functionality.

**Implementation:** `ai_advice.py`, `api.py`, `public/js/ai_report.js` and `hooks.py`.

### 9. Customer Order Portal using Vue.js

Developed an external customer ordering portal integrated with ERPNext.

- Built a customer-facing website using Vue.js.
- Implemented customer authentication, product browsing, shopping cart and order placement.
- Integrated the website with ERPNext using Frappe APIs.
- Created custom Website Order Request and Website Order Item DocTypes.
- Implemented an approval workflow for customer orders.
- Automatically generates a Sales Order after managerial approval.
- Enables customers to track their order status through the portal.

**Implementation:** Vue.js, `api.py`, Custom DocTypes and Workflow.

### 10. Custom Business Dashboard

Developed a centralised dashboard to monitor business operations and key performance indicators.

- Created a custom Page in the Frappe Framework.
- Displays daily sales, active work orders, upcoming batch expiries and rejected quality inspections.
- Visualises sales trends using charts.
- Displays batch expiry information with colour-coded priority indicators.
- Integrated Ollama AI to generate business recommendations based on dashboard metrics.

**Implementation:** `page/zestora_dashboard/` – Python, JavaScript and JSON files.


To demonstrate how standard ERPNext functionalities can be extended using the Frappe Framework to address industry-specific business requirements in a food manufacturing company, while integrating modern technologies such as Artificial Intelligence and external customer portals without modifying the core ERPNext source code.
