from custom_pr.api.common import default_representatives


def apply_representative_defaults(doc, method=None):
	default_representatives(doc, "pr_")


def validate_receipt(doc, method=None):
	import frappe
	from frappe import _
	from frappe.utils import flt

	source = doc.get("pr_source")
	if doc.get_doc_before_save() and doc.has_value_changed("pr_source"):
		frappe.throw(_("The PR receipt link cannot be changed."))
	if not source:
		return
	receipt = frappe.get_doc("PR Donation Entry", source)
	if not doc.get_doc_before_save():
		receipt.check_permission("read")
	if any(doc.get(k) != receipt.get(k) for k in ("company", "custom_branch", "donor")):
		frappe.throw(_("Company, branch and donor must match the PR receipt."))
	from custom_pr.anonymous import TYPES, apply_attribution
	if receipt.donation_type in TYPES:
		apply_attribution(doc, receipt)
	if len(doc.payments) != 1 or any(
		doc.payments[0].get(k) != receipt.get(k) for k in ("mode_of_payment", "currency")
	) or flt(doc.payments[0].donation_amount) != flt(receipt.donation_amount):
		frappe.throw(_("Payment method, currency and amount must match the PR receipt."))
