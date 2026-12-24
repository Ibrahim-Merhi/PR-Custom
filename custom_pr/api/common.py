import frappe
from frappe import _


def default_representatives(doc, prefix=""):
	if not doc.is_new() or not doc.donor:
		return
	# None means unspecified. An explicit empty string means leave blank.
	missing = [key for key in ("identifier", "collector") if getattr(doc, prefix + key) is None]
	if missing:
		values = frappe.db.get_value("Donor", doc.donor, ["custom_identifier", "custom_collector"], as_dict=True) or {}
		for key in missing:
			setattr(doc, prefix + key, values.get("custom_" + key))


def refresh_dates(donor):
	dates = []
	for dt in ("PR Activity", "PR Interest"):
		date = frappe.db.get_value(dt, {"donor": donor, "follow_up_required": 1,
			"follow_up_status": "Open", "status": ["not in", ["Cancelled", "Closed", "Converted"]]}, "min(follow_up_date)")
		if date:
			dates.append(date)
	latest = frappe.db.get_value("PR Activity", {"donor": donor, "status": "Completed"}, "max(activity_date)")
	frappe.db.set_value("Donor", donor, {"custom_last_activity_date": latest,
		"custom_next_follow_up_date": min(dates, default=None)}, update_modified=False)


def sync_follow_up(doc, deleted=False):
	filters = {"reference_type": doc.doctype, "reference_name": doc.name, "custom_pr_follow_up": 1}
	existing = frappe.db.get_value("ToDo", filters, "name")
	active = not deleted and doc.follow_up_required and doc.follow_up_date and doc.status not in ("Cancelled", "Closed", "Converted")
	status = {"Completed": "Closed", "Cancelled": "Cancelled"}.get(doc.follow_up_status, "Open") if active else "Cancelled"
	values = {
		"allocated_to": doc.follow_up_assigned_to or doc.owner,
		"date": doc.follow_up_date,
		"description": _("PR Follow-up"),
		"status": status,
	}
	if existing:
		frappe.db.set_value("ToDo", existing, values)
		if not deleted:
			frappe.get_doc("ToDo", existing).update_in_reference()
	elif status == "Open":
		frappe.get_doc({"doctype": "ToDo", **filters, **values}).insert(ignore_permissions=True)
	refresh_dates(doc.donor)
	old = doc.get_doc_before_save()
	if old and old.donor != doc.donor:
		refresh_dates(old.donor)


def update_from_task(doc, method=None):
	old = doc.get_doc_before_save()
	if not old or not old.get("custom_pr_follow_up") or old.reference_type not in ("PR Activity", "PR Interest"):
		return
	if (old.reference_type, old.reference_name) != (doc.reference_type, doc.reference_name):
		frappe.throw(_("A PR follow-up cannot be moved to another record."))
	if not any(doc.has_value_changed(k) for k in ("status", "date", "allocated_to")):
		return
	source = frappe.get_doc(old.reference_type, old.reference_name)
	source.check_permission("write")
	source.follow_up_status = {"Open": "Open", "Closed": "Completed", "Cancelled": "Cancelled"}[doc.status]
	source.follow_up_date = doc.date
	source.follow_up_assigned_to = doc.allocated_to
	source.save()
