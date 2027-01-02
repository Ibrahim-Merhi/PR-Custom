app_name = "custom_pr"
app_title = "Custom PR"
app_publisher = "Itihad"
app_description = "Public Relations and donor relationship management for ERPNext"
app_email = "itihad@itihad.org"
app_license = "gpl-3.0"
required_apps = ["erpnext", "non_profit"]

before_install = "custom_pr.install.before_install"
after_install = "custom_pr.install.after_install"
before_migrate = ["custom_pr.install.prepare_module_map"]
after_migrate = ["custom_pr.install.after_migrate"]

doctype_js = {
	"Relief Order": "public/js/relief_order.js",
	"Donor": "public/js/donor.js",
	"Donation Entry": "public/js/donation_entry.js",
}

doc_events = {
	"Relief Order": {
		event: "custom_pr.integrations.relief_order.validate_review_fields"
		for event in ("validate", "before_update_after_submit", "before_cancel")
	},
	"Donor": {"before_validate": "custom_pr.donor_names.fill_names"},
	"DocShare": {"validate": "custom_pr.permissions.check_share"},
	"File": {"validate": "custom_pr.permissions.protect_attachment"},
	"ToDo": {"on_update": "custom_pr.api.common.update_from_task"},
	"Donation Entry": {
		"before_print": "custom_pr.anonymous.before_print",
		"before_validate": "custom_pr.integrations.donation_entry.apply_representative_defaults",
	},
}

permission_query_conditions = {
	"PR Donation Entry": "custom_pr.permissions.intake_query",
	"Donor": "custom_pr.permissions.donor_query",
	"PR Activity": "custom_pr.permissions.activity_query",
	"PR Interest": "custom_pr.permissions.interest_query",
	"Donation Entry": "custom_pr.permissions.donation_query",
}

has_permission = {}
for dt in permission_query_conditions:
	has_permission[dt] = "custom_pr.permissions.restricted"
	doc_events.setdefault(dt, {})["validate"] = "custom_pr.permissions.validate_access"

override_doctype_dashboards = {
	"Donor": "custom_pr.integrations.donor_dashboard.get_dashboard_data",
}

fixtures = [
	{"dt": "Role", "filters": [["name", "in", ["PR Director", "PR User", "PR Officer", "PR Manager", "PR Administrator"]]]},
]

override_whitelisted_methods = {
	"frappe.desk.desktop.get_workspace_sidebar_items": "custom_pr.workspace.sidebar",
	"frappe.desk.desktop.get_desktop_page": "custom_pr.workspace.desktop_page",
}

doc_events["Donation Entry"]["validate"] = [
	"custom_pr.permissions.validate_access",
	"custom_pr.integrations.donation_entry.validate_receipt",
]

app_include_js = ["/assets/custom_pr/js/donor_quick_entry_v2.js"]
boot_session = "custom_pr.donor_names.boot_rules"
