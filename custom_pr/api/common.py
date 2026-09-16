import frappe


def default_representatives(doc):
	if not doc.donor or (doc.identifier and doc.collector):
		return
	values = frappe.db.get_value("Donor", doc.donor, ["custom_identifier", "custom_collector"], as_dict=True) or {}
	if not doc.identifier:
		doc.identifier = values.get("custom_identifier")
	if not doc.collector:
		doc.collector = values.get("custom_collector")


def sync_follow_up(doc):
	filters = {"reference_type": doc.doctype, "reference_name": doc.name, "custom_pr_follow_up": 1}
	existing = frappe.db.get_value("ToDo", filters, "name")
	active = bool(doc.follow_up_required and doc.follow_up_date and doc.status not in ("Cancelled", "Closed", "Converted"))
	if not active:
		if existing:
			frappe.db.set_value("ToDo", existing, "status", "Closed")
		return
	values = {
		"allocated_to": doc.follow_up_assigned_to or doc.owner,
		"date": doc.follow_up_date,
		"description": f"{doc.doctype}: {doc.get('subject') or doc.donor}",
		"status": "Open",
	}
	if existing:
		frappe.db.set_value("ToDo", existing, values)
	else:
		todo = frappe.get_doc({"doctype": "ToDo", "reference_type": doc.doctype, "reference_name": doc.name, **values})
		todo.insert(ignore_permissions=True)
		# Marker custom field is installed with the app; tolerate old schemas during tests.
		if frappe.get_meta("ToDo").has_field("custom_pr_follow_up"):
			frappe.db.set_value("ToDo", todo.name, "custom_pr_follow_up", 1)
