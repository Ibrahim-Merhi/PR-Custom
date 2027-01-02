import frappe
from custom_pr.patches.v1_0 import donor_series
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields


DONOR_FIELDS = [
	{"fieldname": "custom_pr_collection", "label": "Shared anonymous donor", "fieldtype": "Select",
		"options": "\nفاعل خير\nفاعلة خير", "read_only": 1, "no_copy": 1, "hidden": 1},
	{"fieldname": "custom_pr_section", "label": "PR Relationship", "fieldtype": "Section Break", "insert_after": "contact_html"},
	{"fieldname": "custom_arabic_name", "label": "Arabic Name", "fieldtype": "Data", "insert_after": "custom_pr_section", "translatable": 1},
	{"fieldname": "custom_identifier", "label": "Identifier", "fieldtype": "Link", "options": "PR Representative", "insert_after": "custom_arabic_name", "in_standard_filter": 1},
	{"fieldname": "custom_collector", "label": "Collector", "fieldtype": "Link", "options": "PR Representative", "insert_after": "custom_identifier", "in_standard_filter": 1},
	{"fieldname": "custom_relationship_status", "label": "Relationship Status", "search_index": 1, "fieldtype": "Select", "options": "Prospect\nActive\nGood\nAt Risk\nInactive", "insert_after": "custom_collector"},
	{"fieldname": "custom_relationship_owner", "label": "Relationship Owner", "fieldtype": "Link", "options": "User", "insert_after": "custom_relationship_status"},
	{"fieldname": "custom_center", "label": "Center / Branch", "fieldtype": "Link", "options": "Branch", "insert_after": "custom_relationship_owner"},
	{"fieldname": "custom_first_relationship_date", "label": "First Relationship Date", "fieldtype": "Date", "insert_after": "custom_center"},
	{"fieldname": "custom_last_activity_date", "label": "Last Activity Date", "fieldtype": "Date", "read_only": 1, "insert_after": "custom_first_relationship_date"},
	{"fieldname": "custom_next_follow_up_date", "label": "Next Follow-up Date", "fieldtype": "Date", "read_only": 1, "insert_after": "custom_last_activity_date"},
	{"fieldname": "custom_pr_notes", "label": "PR Notes", "permlevel": 8, "fieldtype": "Small Text", "insert_after": "custom_next_follow_up_date"},
	{"fieldname": "custom_legacy_code", "label": "Legacy Code", "fieldtype": "Data", "unique": 1, "hidden": 1, "insert_after": "custom_pr_notes"},
	{"fieldname": "custom_english_name", "label": "English Name", "fieldtype": "Data", "insert_after": "custom_legacy_code"},
	{"fieldname": "custom_legacy_center_code", "label": "Legacy Center Code", "fieldtype": "Data", "hidden": 1, "insert_after": "custom_english_name"},
	{"fieldname": "custom_legacy_description", "label": "Legacy Description", "fieldtype": "Long Text", "insert_after": "custom_legacy_center_code"},
	{"fieldname": "custom_contact_address", "label": "Contact Address", "fieldtype": "Small Text", "insert_after": "custom_legacy_description"},
	{"fieldname": "custom_other_phones", "label": "Other Phones", "fieldtype": "Data", "insert_after": "custom_contact_address"},
	{"fieldname": "custom_preferred_contact_method", "label": "Preferred Contact Method", "fieldtype": "Data", "insert_after": "custom_other_phones"},
]

def profile_fields():
	previous = "custom_preferred_contact_method"
	for key, label, kind, options, party in (
		("mobile", "Mobile", "Data", "Phone", None),
		("country", "Country", "Link", "Country", None),
		("state", "State", "Link", "State", None),
		("city", "City", "Data", None, None),
		("operation_region", "Operation Region", "Data", None, None),
		("preferred_language", "Preferred Language", "Link", "Language", None),
		("relationship_type", "Relationship Type", "Data", None, None),
		("birth_date", "Date of Birth", "Date", None, "Individual"),
		("gender", "Gender", "Link", "Gender", "Individual"),
		("nationality", "Nationality", "Link", "Country", "Individual"),
		("occupation", "Occupation", "Data", None, "Individual"),
		("workplace", "Workplace", "Data", None, "Individual"),
		("work_details", "Work Details", "Small Text", None, "Individual"),
		("organization_type", "Organization Type", "Data", None, "Organization"),
		("registration_number", "Registration Number", "Data", None, "Organization"),
		("industry", "Industry", "Data", None, "Organization"),
		("website", "Website", "Data", "URL", "Organization"),
		("primary_contact", "Primary Contact", "Link", "Contact", "Organization"),
	):
		field = dict(fieldname="custom_" + key, label=label, fieldtype=kind, insert_after=previous)
		if options:
			field["options"] = options
		if party:
			field["depends_on"] = f"eval:doc.donor_type=='{party}'"
		if key == "state":
			field["search_index"] = 1
		yield field
		previous = field["fieldname"]


def donor_layout(meta):
	"""Define the shared information section and the PR profile tabs."""
	fields = {f["fieldname"]: f.copy() for f in [*DONOR_FIELDS, *profile_fields()]}
	# Relief Management and PR use the same Donor and the same State master.
	yield dict(fieldname="custom_pr_information", fieldtype="Section Break", label="Information", insert_after="donor_name")
	state = fields.pop("custom_state")
	state.update(insert_after="donor_type", in_standard_filter=1, in_list_view=1,
		allow_in_quick_entry=1, hidden=0, reqd=1)
	yield state
	order = [
		("identity", "Section Break", "Names"),
		"arabic_name", ("names_col", "Column Break", ""), "english_name",
		("personal", "Section Break", "Personal details"),
		"birth_date", "gender", ("personal_col", "Column Break", ""), "nationality",
		("employment", "Section Break", "Employment"),
		"occupation", "workplace", ("work_col", "Column Break", ""), "work_details",
		("organization", "Section Break", "Organization details"),
		"organization_type", "registration_number", "industry",
		("org_col", "Column Break", ""), "primary_contact", "website",
		("contact_tab", "Tab Break", "Contact and location"),
		("preferences", "Section Break", "Contact preferences"),
		"mobile", "other_phones", ("contact_col", "Column Break", ""),
		"preferred_contact_method", "preferred_language",
		("location", "Section Break", "Location"),
		"country", "city", "contact_address", ("address_col", "Column Break", ""),
		"operation_region",
		("relationship_tab", "Tab Break", "Relationship"),
		"pr_section", "relationship_status", "relationship_type", "relationship_owner",
		("team_col", "Column Break", ""), "center", "identifier", "collector",
		("dates", "Section Break", "Key dates"),
		"first_relationship_date", ("activity_col", "Column Break", ""), "last_activity_date",
		("next_col", "Column Break", ""), "next_follow_up_date",
		("notes_section", "Section Break", "Notes"), "pr_notes", "legacy_description",
		"legacy_center_code", "legacy_code", "pr_collection",
	]
	previous = next((key for key in ("custom_mandoub", "reference_phone", "custom_accounts", "contact_html") if meta.has_field(key)), "email")
	for item in order:
		if isinstance(item, tuple):
			key, kind, label = item
			field = dict(fieldname="custom_pr_" + key, label=label, fieldtype=kind)
			if key in ("personal", "employment", "organization"):
				party = "Organization" if key == "organization" else "Individual"
				field["depends_on"] = f"eval:doc.donor_type=='{party}'"
		else:
			field = fields.pop("custom_" + item)
			# Preserve any pre-existing site-specific field definitions.
			if meta.has_field(field["fieldname"]):
				field = {"fieldname": field["fieldname"]}
				if item == "pr_notes":
					# Older installs created the notes field at level zero.
					field["permlevel"] = 8
		field["insert_after"] = previous
		previous = field["fieldname"]
		yield field
	if fields:
		raise ValueError(f"Missing donor layout entries: {list(fields)}")


DONATION_FIELDS = [
	{"fieldname": "pr_relationship_section", "label": "PR Relationship Snapshot", "fieldtype": "Section Break", "insert_after": "donor_type"},
	{"fieldname": "pr_identifier", "label": "Identifier", "fieldtype": "Link", "options": "PR Representative", "insert_after": "pr_relationship_section", "allow_on_submit": 0, "in_standard_filter": 1},
	{"fieldname": "pr_collector", "label": "PR Collector", "fieldtype": "Link", "options": "PR Representative", "insert_after": "pr_identifier", "allow_on_submit": 0, "in_standard_filter": 1},
	{"fieldname": "pr_receipt_state", "label": "State", "fieldtype": "Link", "options": "State",
		"insert_after": "pr_collector", "read_only": 1, "no_copy": 1, "print_hide": 1, "depends_on": "eval:doc.pr_receipt_state"},
	{"fieldname": "pr_source", "label": "PR Donation Entry", "fieldtype": "Link", "options": "PR Donation Entry", "insert_after": "pr_collector", "read_only": 1, "no_copy": 1, "unique": 1, "depends_on": "eval:doc.pr_source"},
]

TODO_FIELDS = [
	{"fieldname": "custom_pr_follow_up", "label": "PR Follow-up", "fieldtype": "Check", "hidden": 1, "read_only": 1, "insert_after": "reference_name"},
]


def ensure_custom_fields():
	if frappe.db.exists("DocType", "Donor"):
		meta = frappe.get_meta("Donor")
		create_custom_fields({"Donor": list(donor_layout(meta))}, update=True)
		# The former profile tab is layout metadata only. Keep every data field.
		tab = frappe.db.exists("Custom Field", {"dt": "Donor", "fieldname": "custom_pr_profile_tab", "fieldtype": "Tab Break"})
		if tab:
			frappe.delete_doc("Custom Field", tab, ignore_permissions=True)
			frappe.clear_cache(doctype="Donor")
		arrange_donor_details()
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
	for role in ("PR Director", "PR User", "PR Officer", "PR Manager", "PR Administrator"):
		if not frappe.db.exists("Role", role):
			frappe.get_doc({"doctype": "Role", "role_name": role}).insert(ignore_permissions=True)


def ensure_access():
	from frappe.permissions import add_permission, update_permission_property

	for role in ("PR User", "PR Director"):
		for dt in ("Donor", "Donor Type", "State"):
			if frappe.db.exists("DocType", dt) and not frappe.db.exists("Custom DocPerm", {"parent": dt, "role": role, "permlevel": 0, "if_owner": 0}):
				add_permission(dt, role)
				if dt == "Donor":
					for right in (["report", "create", "write", "delete", "export", "print"] if role == "PR Director" else ["report"]):
						update_permission_property(dt, role, 0, right, 1)
				frappe.clear_cache(doctype=dt)


	for dt in ("Company", "Branch", "Mode of Payment"):
		if frappe.db.exists("DocType", dt) and not frappe.db.exists("Custom DocPerm", {"parent": dt, "role": "PR User"}):
			add_permission(dt, "PR User", ptype="select")
			frappe.clear_cache(doctype=dt)

	for role in ("PR Director", "System Manager"):
		if not frappe.db.exists("Custom DocPerm", {"parent": "Donor", "role": role, "permlevel": 8}):
			add_permission("Donor", role, 8)
			update_permission_property("Donor", role, 8, "write", 1)
	frappe.clear_cache(doctype="Donor")


def prepare_module_map():
	"""Frappe v15 can retain a pre-get-app module map in the current process."""
	if "custom_pr" not in (frappe.local.app_modules or {}).get("custom_pr", []):
		frappe.cache.delete_value("app_modules")
		frappe.setup_module_map(include_all_apps=True)
	if frappe.local.module_app.get("custom_pr") != "custom_pr":
		frappe.throw(frappe._("Custom PR module registration failed. Check sites/apps.txt and modules.txt."))


def require_pr_schema():
	for name in ("PR Representative", "PR Activity", "PR Interest", "PR Interest Project", "PR Settings", "PR State Access"):
		if frappe.db.get_value("DocType", name, "module") != "Custom PR":
			frappe.throw(frappe._("Missing PR DocType {0}. Run bench migrate before creating donor links.").format(name))


def before_install():
	prepare_module_map()
	if frappe.db.exists("Workspace", "PR"):
		frappe.throw(frappe._("A PR workspace already exists. Resolve the name conflict before upgrading."))
	for app in ("accounting_custom", "relief_management", "hrms"):
		if app not in frappe.get_installed_apps():
			frappe.throw(f"Custom PR requires {app}.")


def after_install():
	require_pr_schema()
	from custom_pr.patches.v1_0.migrate_donor_representatives import execute

	frappe.db.set_single_value("PR Settings", "access_basis", "State")
	ensure_roles()
	ensure_custom_fields()
	ensure_access()
	execute()
	donor_series.execute()
	repair_default_sponsor()


def after_migrate():
	require_pr_schema()
	if frappe.db.get_single_value("PR Settings", "access_basis") != "State":
		frappe.db.set_single_value("PR Settings", "access_basis", "State")
	ensure_roles()
	ensure_custom_fields()
	ensure_access()
	donor_series.configure()
	repair_default_sponsor()


def arrange_donor_details():
	"""Keep one shared field per value and preserve unrelated site fields."""
	import json
	from frappe.custom.doctype.property_setter.property_setter import make_property_setter

	meta = frappe.get_meta("Donor")
	names = [f.fieldname for f in meta.fields]

	def move_after(anchor, fields):
		if anchor not in names:
			return
		group = [key for key in fields if key in names]
		for key in group:
			names.remove(key)
		index = names.index(anchor) + 1
		names[index:index] = group

	def set_field(key, prop, value, kind="Check"):
		if key in names:
			make_property_setter("Donor", key, prop, value, kind)

	move_after("donor_name", ["custom_pr_information", "professional_title", "donor_type",
		"custom_state", "column_break_5", "custom_phone_numper", "reference_name", "reference_phone"])
	move_after("donor_name", ["custom_pr_identity", "custom_arabic_name", "custom_pr_names_col", "custom_english_name"])
	move_after("reference_phone", ["pan_number"])
	set_field("custom_arabic_name", "label", "Donor Name Arabic", "Data")
	set_field("custom_english_name", "label", "Donor Name English", "Data")
	move_after("custom_pr_preferences", ["email"])
	# Also pick up site-specific address inputs from the shared Details tab.
	addresses = []
	tab = None
	for field in meta.fields:
		if field.fieldtype == "Tab Break":
			tab = field.fieldname
		if tab not in (None, "custom_pr_contact_tab") or field.fieldname == "custom_contact_address":
			continue
		if field.fieldtype not in ("Data", "Text", "Small Text", "Long Text", "Link", "Text Editor"):
			continue
		label = (field.label or "").lower()
		if "address" in field.fieldname.lower() or "address" in label or "عنوان" in label:
			if "email" not in field.fieldname.lower() and "email" not in label and field.options != "Email":
				addresses.append(field.fieldname)
	move_after("custom_city", ["custom_contact_address", "custom_pr_address_col", "custom_operation_region"])
	move_after("custom_operation_region", [*addresses, "address_contacts", "address_html", "column_break_9", "contact_html", "custom_column_break_jets3"])
	if "custom_accounts_section" in names:
		mandoub = "custom_mandoub" if "custom_mandoub" in names else "custom_collector"
		move_after("custom_accounts_section", [mandoub, "custom_accounts"])
		set_field("custom_accounts_section", "label", "Accounts", "Data")
		set_field(mandoub, "label", "Mandoub", "Data")
	set_field("address_contacts", "hidden", "1")
	set_field("custom_column_break_jets3", "hidden", "1")
	make_property_setter("Donor", None, "field_order", json.dumps(names), "Data", for_doctype=True)
	frappe.clear_cache(doctype="Donor")


def repair_default_sponsor():
	"""Relief's static Link default is outside the records updated by rename_doc."""
	from frappe.custom.doctype.property_setter.property_setter import make_property_setter

	if not frappe.db.exists("DocType", "Relief Order"):
		return
	field = frappe.get_meta("Relief Order").get_field("default_sponsor")
	legacy = "مؤسسة نماء"
	if not field or field.options != "Donor" or field.default != legacy:
		return
	if frappe.db.exists("Donor", legacy):
		return
	matches = frappe.get_all("Donor", filters={"custom_pr_previous_id": legacy}, pluck="name", limit=2)
	value = matches[0] if len(matches) == 1 else ""
	make_property_setter("Relief Order", "default_sponsor", "default", value, "Text")
	frappe.clear_cache(doctype="Relief Order")
