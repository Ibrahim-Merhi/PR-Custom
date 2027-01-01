import frappe
from frappe import _

PRIVILEGED = {"PR Director", "PR Manager", "PR Administrator", "System Manager"}
PR_ROLES = PRIVILEGED | {"PR User", "PR Officer"}


def _can_view_sensitive(user=None):
	return bool(PRIVILEGED.intersection(frappe.get_roles(user)))


def regular_pr(user=None):
	roles = set(frappe.get_roles(user or frappe.session.user))
	return "PR User" in roles and not roles & (PRIVILEGED | {"Accounts Manager", "Finance Officer"})


def allowed_states(user=None):
	user = user or frappe.session.user
	if not regular_pr(user):
		return None
	return set(frappe.get_all("PR State Access", filters={
		"parent": "PR Settings", "parenttype": "PR Settings", "user": user
	}, pluck="state")) - {None, ""}


def donor_query(user=None):
	states = allowed_states(user)
	if states is None:
		return ""
	if not states:
		return "1=0"
	values = ", ".join(frappe.db.escape(state) for state in sorted(states))
	return f"`tabDonor`.`custom_state` in ({values})"


def linked_query(doctype, user=None):
	condition = donor_query(user)
	if condition:
		return f"`tab{doctype}`.`donor` in (select name from `tabDonor` where {condition})"
	return ""


def activity_query(user=None):
	conditions = [linked_query("PR Activity", user)]
	if not _can_view_sensitive(user):
		conditions.append("`tabPR Activity`.`clearance_level` in ('Public', 'Internal')")
	return " and ".join(filter(None, conditions))


def interest_query(user=None):
	return linked_query("PR Interest", user)


def donation_query(user=None):
	return "1=0" if regular_pr(user) else ""


def intake_query(user=None):
	if not regular_pr(user):
		return ""
	owner = frappe.db.escape(user or frappe.session.user)
	return f"`tabPR Donation Entry`.`owner` = {owner} and " + linked_query("PR Donation Entry", user)


def restricted(doc, user=None, ptype=None):
	# Never grant access here. Other apps and native permissions still apply.
	if doc.doctype == "PR Activity" and not _can_view_sensitive(user):
		if doc.clearance_level not in ("Public", "Internal"):
			return False
	states = allowed_states(user)
	if states is None:
		return None
	if doc.doctype == "Donation Entry":
		return False
	if doc.doctype == "PR Donation Entry" and doc.owner != (user or frappe.session.user):
		return False
	if doc.doctype == "Donor":
		if ptype in ("write", "create", "delete", "share") or doc.get("custom_state") not in states:
			return False
	elif not doc.donor or frappe.db.get_value("Donor", doc.donor, "custom_state") not in states:
		return False


def validate_access(doc, method=None):
	if doc.doctype == "Donor":
		previous = doc.get_doc_before_save()
		kind = doc.get("custom_pr_collection")
		if doc.is_new() and kind and not doc.flags.creating_shared_donor:
			frappe.throw(_("Create shared donors from PR Settings."), frappe.PermissionError)
		if previous and (previous.get("custom_pr_collection") or kind):
			if previous.get("custom_pr_collection") != kind or previous.custom_state != doc.custom_state:
				frappe.throw(_("The shared donor type and state cannot change."))
			frappe.only_for("Accounts Manager")
		check_account_rows(doc)
	if restricted(doc, frappe.session.user, "write") is False:
		frappe.throw(_("Access denied"), frappe.PermissionError)
	if doc.doctype in ("PR Activity", "PR Interest"):
		frappe.has_permission("Donor", "read", doc=doc.donor, throw=True)
		if doc.follow_up_required and not doc.follow_up_assigned_to:
			frappe.throw(_("Assign the follow-up to a user."))
		if doc.status == "Converted" and doc.has_value_changed("status") and not _can_view_sensitive():
			frappe.throw(_("Only PR management can confirm conversion."), frappe.PermissionError)


def check_share(doc, method=None):
	# Frappe v15 combines explicit shares with query conditions using OR.
	if doc.share_doctype not in ("Donor", "PR Activity", "PR Interest", "Donation Entry", "PR Donation Entry"):
		return
	if doc.everyone or (doc.user and allowed_states(doc.user) is not None):
		frappe.throw(_("Use PR Settings to grant donor access."), frappe.PermissionError)


def protect_attachment(doc, method=None):
	if doc.attached_to_doctype in ("PR Interest", "PR Activity", "PR Donation Entry") and not doc.is_private:
		frappe.throw(_("PR attachments must be private."))


def activity_permission(doc, user=None, permission_type=None, ptype=None):
	"""Support workers still referencing the previous hook during a rolling upgrade."""
	return restricted(doc, user, ptype or permission_type)


def check_account_rows(doc):
	if "Accounts Manager" in frappe.get_roles():
		return
	previous = doc.get_doc_before_save()
	before = previous.get("custom_accounts") if previous else []
	after = doc.get("custom_accounts") or []
	if sorted(row.name or "" for row in before or []) != sorted(row.name or "" for row in after):
		frappe.throw(_("Only Accounts Managers can add or remove donor accounts."), frappe.PermissionError)
