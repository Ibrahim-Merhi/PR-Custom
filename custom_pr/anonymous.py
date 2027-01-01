"""Anonymous collections use dedicated parties, never a new donor per receipt."""
import re

import frappe
from frappe import _
from frappe.utils import cint
from accounting_custom.accounting.donor_accounts import get_donor_account

from custom_pr.permissions import allowed_states

NAMED = "Named Donor"
MALE = "فاعل خير"
FEMALE = "فاعلة خير"
TYPES = (MALE, FEMALE)


def validate_party(donor, company, state, kind):
	if frappe.db.get_value("Donor", donor, "custom_pr_collection") != kind:
		frappe.throw(_("Select a dedicated shared donor of the same Donation Type."))
	if frappe.db.get_value("Donor", donor, "custom_state") != state:
		frappe.throw(_("The shared donor must belong to the selected State."))
	get_donor_account(donor, company)


def validate_mappings(rows):
	seen = set()
	for row in rows:
		key = (row.company, row.state, row.donation_type)
		if key in seen:
			frappe.throw(_("Choose only one shared donor per company, State and Donation Type."))
		seen.add(key)
		validate_party(row.donor, row.company, row.state, row.donation_type)


def representative(name):
	rep = frappe.get_doc("PR Representative", name)
	rep.check_permission("read")
	if rep.status != "Active":
		frappe.throw(_("Select an active PR Representative."))
	return rep


def receipt_label(doc):
	if doc.donation_type not in TYPES:
		return doc.donor_name
	if cint(doc.show_alias) and doc.alias_name:
		return f"{doc.donation_type} ({doc.alias_name})"
	return doc.donation_type


def prepare(doc):
	doc.donation_type = doc.donation_type or NAMED
	if doc.donation_type == NAMED:
		if not doc.donor:
			frappe.throw(_("Select a donor."))
		if frappe.db.get_value("Donor", doc.donor, "custom_pr_collection"):
			frappe.throw(_("Choose an anonymous Donation Type for a shared donor."))
		for key in ("mandoub", "reference_name", "reference_phone", "state", "alias_name"):
			doc.set(key, None)
		doc.show_alias = 0
		return
	if doc.donation_type not in TYPES or not doc.mandoub:
		frappe.throw(_("Select an anonymous Donation Type and Mandoub."))
	mandoub = representative(doc.mandoub)
	doc.state = doc.state or mandoub.state
	if not doc.state:
		frappe.throw(_("Select a State for this donation."))
	states = allowed_states()
	if states is not None and doc.state not in states:
		frappe.throw(_("State is outside your PR assignments."), frappe.PermissionError)
	doc.reference_phone = representative(doc.reference_name).phone_number if doc.reference_name else None
	doc.alias_name = (doc.alias_name or "").strip()
	if doc.alias_name and not re.fullmatch(r"[\w .،'’\-\u064b-\u065f]{1,60}", doc.alias_name):
		frappe.throw(_("Enter a short alias using letters, numbers, spaces or initials."))
	if cint(doc.show_alias) and not doc.alias_name:
		frappe.throw(_("Enter an alias before enabling Show Alias on Receipt."))
	doc.donor = frappe.db.get_value("PR Anonymous Account", {
		"parenttype": "PR Settings", "parent": "PR Settings", "parentfield": "anonymous_accounts",
		"company": doc.company, "state": doc.state, "donation_type": doc.donation_type,
	}, "donor")
	if not doc.donor:
		frappe.throw(_("No shared donor configured for this company, State and Donation Type in PR Settings."))
	validate_party(doc.donor, doc.company, doc.state, doc.donation_type)
	doc.donor_name = receipt_label(doc)


def apply_attribution(doc, receipt):
	doc.is_anonymous_male = int(receipt.donation_type == MALE)
	doc.is_anonymous_female = int(receipt.donation_type == FEMALE)
	doc.pr_receipt_state = receipt.state
	doc.pr_collector = receipt.mandoub
	doc.pr_identifier = receipt.reference_name
	doc.donor_name = receipt.donation_type


def before_print(doc, method=None, *args, **kwargs):
	"""Supply only the public label to the print copy, including the Arabic receipt."""
	if not doc.get("pr_source"):
		return
	receipt = frappe.db.get_value("PR Donation Entry", doc.pr_source,
		["donation_type", "alias_name", "show_alias", "donor"], as_dict=True)
	if not receipt or receipt.donation_type not in TYPES or receipt.donor != doc.donor:
		return
	# The accounting template otherwise fetches phone and title from the party.
	doc.donor_name = receipt_label(receipt)
	doc.donor = doc.pr_receipt_state = None
	doc.is_anonymous_male = doc.is_anonymous_female = 0
	doc.pr_collector = doc.pr_identifier = doc.remarks = None


@frappe.whitelist(methods=["POST"])
def create_shared_donor(company: str, state: str, donation_type: str, account: str):
	"""One-time setup, without placeholder contact information or individual registration."""
	from accounting_custom.accounting.donation_gl import get_account_details

	frappe.only_for("Accounts Manager")
	settings = frappe.get_single("PR Settings")
	settings.check_permission("write")
	frappe.has_permission("Donor", "create", throw=True)
	for dt, name in (("State", state), ("Company", company), ("Account", account)):
		frappe.has_permission(dt, "read", doc=name, throw=True)
	if donation_type not in TYPES:
		frappe.throw(_("Select an anonymous Donation Type."))
	if any((r.company, r.state, r.donation_type) == (company, state, donation_type)
		for r in settings.anonymous_accounts):
		frappe.throw(_("This company, State and Donation Type already have a shared donor."))
	get_account_details(account, company)
	donor = frappe.get_doc(dict(doctype="Donor", donor_name=f"{donation_type} — {state} — {company}",
		custom_state=state, custom_arabic_name=donation_type, custom_english_name="Anonymous Donor",
		custom_pr_collection=donation_type, custom_accounts=[dict(company=company, account=account)]))
	donor.flags.creating_shared_donor = True
	donor.insert()
	settings.append("anonymous_accounts", dict(company=company, state=state, donation_type=donation_type,
		donor=donor.name))
	settings.save()
	return donor.name
