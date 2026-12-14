# Zestora Foods – ERPNext Customisation

## About Zestora Foods

Zestora Foods is a South Indian food manufacturing company specialising in traditional snacks and savouries.

This project focuses on implementing and customising ERPNext to meet the company's business requirements across manufacturing, inventory management, quality control, food safety, regulatory compliance and customer service.

## Implemented Customisations

### 1. Allergen Management

Ensures food safety by preventing allergen cross-contamination during manufacturingin job cards.

- Added custom fields in the Item DocType to maintain allergen information.
- Implemented validation in the Job Card to check whether the previous production on the same line involved allergens.
- Integrated the validation through document events in `hooks.py`.

**Implementation:** `allergen.py`


### 2. BOM Complaint Revision Management

Requesting new BOM from manufacturing manager by automatically creating change  recipe  request based on recurring customer complaints.

- Tracks recipe-related complaints through the Issue DocType.
- Automatically creates a Recipe Change Request when the complaint threshold reaches five.
- Implements a workflow covering Draft, Investigation, Trial and Acceptance and Activation.
- Enables the Manufacturing Manager to provide a revised BOM and the Quality Manager to evaluate and approve the recipe.

**Implementation:** `complaint.py`


### 3. Batch Expiry Notification

Reduces Stock wastage by providing early notifications about upcoming batch expiries.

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
-Added gift_label.js in public/js 




### Zestora Foods

A food Manufacturing Company

### Installation

You can install this app using the [bench](https://github.com/frappe/bench) CLI:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch version-16
bench install-app zestora_foods
```

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/zestora_foods
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

### License

mit
