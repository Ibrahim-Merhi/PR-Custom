import frappe
from frappe import _
from frappe.model.rename_doc import rename_doc


def execute():
	"""Keep existing workspace references while moving the public route to /app/pr."""
	old = frappe.db.get_value("Workspace", "Custom PR", ["module", "public"], as_dict=True)
	if not old or old.module != "Custom PR" or not old.public:
		return
	if frappe.db.exists("Workspace", "PR"):
		frappe.throw(_("A PR workspace already exists. Resolve the name conflict before upgrading."))
	rename_doc("Workspace", "Custom PR", "PR", force=True, ignore_permissions=True)
	frappe.db.set_value("Workspace", "PR", {"label": "PR", "title": "PR"}, update_modified=False)
