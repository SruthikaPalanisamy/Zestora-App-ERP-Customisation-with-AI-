app_name = "zestora_foods"
app_title = "Zestora Foods"
app_publisher = "Sruthika"
app_description = "A food Manufacturing Company"
app_email = "sruthi38655@gmail.com"
app_license = "mit"

doc_events = {
    "Job Card": {
        "validate": "zestora_foods.allergen.warn",
    } , 
    "Food Compliance Record": {
        "validate": "zestora_foods.remainder.check"
    } ,
    "Issue" : {
        "on_update" : "zestora_foods.complaint.revise_bom"
    } , 
        "Stock Entry": {
        "validate": "zestora_foods.process_loss.find_loss",
        "before_submit": "zestora_foods.api.check_loss",
    },
}

scheduler_events = {
    "daily": [
        "zestora_foods.remainder.send_reminders" ,
    ] , 
    "cron": {
        "30 8 * * 1-6": [
            "zestora_foods.batch.batch_expiry" ,
        ] ,
    } ,
    
}

app_include_js = [
    "/assets/zestora_foods/js/ai_report.js"
]

doctype_js = {
    "Issue": "public/js/issue.js",
    "Delivery Note": "public/js/delivery.js",

}


fixtures = [
    {
        "dt": "Custom Field",
        "filters": [["module", "=", "zestora_foods"]]
    },
    {
        "dt": "Workflow",
        "filters": [["name", "in", ["Recipe Change Workflow"]]]
    },
    {
        "dt": "Workflow State"
    },
    {
        "dt": "Workflow Action Master"
    },
    {
        "dt": "Property Setter",
        "filters": [["module", "=", "zestora_foods"]]
    }
]


# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "zestora_foods",
# 		"logo": "/assets/zestora_foods/logo.png",
# 		"title": "Zestora Foods",
# 		"route": "/zestora_foods",
# 		"has_permission": "zestora_foods.api.permission.has_app_permission",
# 	}
# ]

# The dock, the rail down the left of the desk, is a document rather than a hook. Author it in
# Manage Dock on a developer-mode site and press Export to App, and it is written to
# `zestora_foods/dock/zestora_foods/zestora_foods.json` for git to carry. An app that ships none has no
# rail: its sidebar gets a switcher in the header instead.
#
# A companion app, one that extends a host app rather than standing on its own, says so with
# `mount_on` on that same record, and its entries are appended to the host's rail. Mounting keeps
# the companion off the apps screen, so it takes precedence over any add_to_apps_screen above.

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/zestora_foods/css/zestora_foods.css"
# app_include_js = "/assets/zestora_foods/js/zestora_foods.js"

# include js, css files in header of web template
# web_include_css = "/assets/zestora_foods/css/zestora_foods.css"
# web_include_js = "/assets/zestora_foods/js/zestora_foods.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "zestora_foods/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_kanban_js = {"doctype" : "public/js/doctype_kanban.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "zestora_foods/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "zestora_foods.utils.jinja_methods",
# 	"filters": "zestora_foods.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "zestora_foods.install.before_install"
# after_install = "zestora_foods.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "zestora_foods.uninstall.before_uninstall"
# after_uninstall = "zestora_foods.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "zestora_foods.utils.before_app_install"
# after_app_install = "zestora_foods.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "zestora_foods.utils.before_app_uninstall"
# after_app_uninstall = "zestora_foods.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "zestora_foods.build.after_build"

# To hook into the build process of other apps
# The list of apps being built is passed as an argument

# after_app_build = "zestora_foods.build.after_app_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "zestora_foods.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["zestora_foods.search.awesomebar_results"]

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"zestora_foods.tasks.all"
# 	],
# 	"daily": [
# 		"zestora_foods.tasks.daily"
# 	],
# 	"hourly": [
# 		"zestora_foods.tasks.hourly"
# 	],
# 	"weekly": [
# 		"zestora_foods.tasks.weekly"
# 	],
# 	"monthly": [
# 		"zestora_foods.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "zestora_foods.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "zestora_foods.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "zestora_foods.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "zestora_foods.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["zestora_foods.utils.before_request"]
# after_request = ["zestora_foods.utils.after_request"]

# Job Events
# ----------
# before_job = ["zestora_foods.utils.before_job"]
# after_job = ["zestora_foods.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"zestora_foods.auth.validate"
# ]

# on_social_login = "zestora_foods.auth.on_social_login"

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

