import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields


DONOR_FIELDS = [
	{"fieldname": "custom_pr_section", "label": "PR Relationship", "fieldtype": "Section Break", "insert_after": "contact_html"},
	{"fieldname": "custom_arabic_name", "label": "Arabic Name", "fieldtype": "Data", "insert_after": "custom_pr_section", "translatable": 1},
	{"fieldname": "custom_identifier", "label": "Identifier", "fieldtype": "Link", "options": "PR Representative", "insert_after": "custom_arabic_name", "in_standard_filter": 1},
	{"fieldname": "custom_collector", "label": "Collector", "fieldtype": "Link", "options": "PR Representative", "insert_after": "custom_identifier", "in_standard_filter": 1},
	{"fieldname": "custom_relationship_status", "label": "Relationship Status", "fieldtype": "Select", "options": "Prospect\nActive\nGood\nAt Risk\nInactive", "insert_after": "custom_collector"},
	{"fieldname": "custom_relationship_owner", "label": "Relationship Owner", "fieldtype": "Link", "options": "User", "insert_after": "custom_relationship_status"},
	{"fieldname": "custom_center", "label": "Center / Branch", "fieldtype": "Link", "options": "Branch", "insert_after": "custom_relationship_owner"},
	{"fieldname": "custom_first_relationship_date", "label": "First Relationship Date", "fieldtype": "Date", "insert_after": "custom_center"},
	{"fieldname": "custom_last_activity_date", "label": "Last Activity Date", "fieldtype": "Date", "read_only": 1, "insert_after": "custom_first_relationship_date"},
	{"fieldname": "custom_next_follow_up_date", "label": "Next Follow-up Date", "fieldtype": "Date", "read_only": 1, "insert_after": "custom_last_activity_date"},
	{"fieldname": "custom_pr_notes", "label": "PR Notes", "fieldtype": "Small Text", "insert_after": "custom_next_follow_up_date"},
	{"fieldname": "custom_legacy_code", "label": "Legacy Code", "fieldtype": "Data", "unique": 1, "hidden": 1, "insert_after": "custom_pr_notes"},
	{"fieldname": "custom_english_name", "label": "English Name", "fieldtype": "Data", "insert_after": "custom_legacy_code"},
	{"fieldname": "custom_legacy_center_code", "label": "Legacy Center Code", "fieldtype": "Data", "hidden": 1, "insert_after": "custom_english_name"},
	{"fieldname": "custom_legacy_description", "label": "Legacy Description", "fieldtype": "Long Text", "insert_after": "custom_legacy_center_code"},
	{"fieldname": "custom_contact_address", "label": "Contact Address", "fieldtype": "Small Text", "insert_after": "custom_legacy_description"},
	{"fieldname": "custom_other_phones", "label": "Other Phones", "fieldtype": "Data", "insert_after": "custom_contact_address"},
	{"fieldname": "custom_preferred_contact_method", "label": "Preferred Contact Method", "fieldtype": "Data", "insert_after": "custom_other_phones"},
]

DONATION_FIELDS = [
	{"fieldname": "pr_relationship_section", "label": "PR Relationship Snapshot", "fieldtype": "Section Break", "insert_after": "donor_type"},
	{"fieldname": "pr_identifier", "label": "Identifier", "fieldtype": "Link", "options": "PR Representative", "insert_after": "pr_relationship_section", "allow_on_submit": 0, "in_standard_filter": 1},
	{"fieldname": "pr_collector", "label": "PR Collector", "fieldtype": "Link", "options": "PR Representative", "insert_after": "pr_identifier", "allow_on_submit": 0, "in_standard_filter": 1},
]

TODO_FIELDS = [
	{"fieldname": "custom_pr_follow_up", "label": "PR Follow-up", "fieldtype": "Check", "hidden": 1, "read_only": 1, "insert_after": "reference_name"},
]


def ensure_custom_fields():
	if frappe.db.exists("DocType", "Donor"):
		create_custom_fields({"Donor": DONOR_FIELDS}, update=True)
	if frappe.db.exists("DocType", "Donation Entry"):
		create_custom_fields({"Donation Entry": DONATION_FIELDS}, update=True)
	if frappe.db.exists("DocType", "ToDo"):
		create_custom_fields({"ToDo": TODO_FIELDS}, update=True)
	_hide_legacy_reference()


def _hide_legacy_reference():
	if not frappe.db.exists("DocType", "Donor") or not frappe.get_meta("Donor").has_field("reference"):
		return
	frappe.make_property_setter({"doctype": "Donor", "fieldname": "reference", "property": "hidden", "value": "1", "property_type": "Check"})
	frappe.clear_cache(doctype="Donor")


def ensure_roles():
	for role in ("PR User", "PR Officer", "PR Manager", "PR Administrator"):
		if not frappe.db.exists("Role", role):
			frappe.get_doc({"doctype": "Role", "role_name": role}).insert(ignore_permissions=True)


def after_install():
	if "accounting_custom" not in frappe.get_installed_apps():
		frappe.throw("Custom PR requires the local Accounting Custom app.")
	ensure_roles()
	ensure_custom_fields()


def after_migrate():
	ensure_roles()
	ensure_custom_fields()
