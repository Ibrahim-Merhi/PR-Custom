import frappe


def apply_representative_defaults(doc, method=None):
	"""Snapshot PR roles once; never replace an explicit or historical value."""
	if not doc.donor or (doc.pr_identifier and doc.pr_collector):
		return
	values = frappe.db.get_value("Donor", doc.donor, ["custom_identifier", "custom_collector"], as_dict=True) or {}
	if not doc.pr_identifier:
		doc.pr_identifier = values.get("custom_identifier")
	if not doc.pr_collector:
		doc.pr_collector = values.get("custom_collector")
