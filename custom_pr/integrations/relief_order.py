import frappe
from frappe import _


REVIEW_FIELDS = {
	"order_details": ("Relief User", ("Draft",)),
	"recommendations": ("Relief Coordinator", ("Waiting RC Approval", "In RC Review")),
	"recommendations_am": ("Area Manager", ("Waiting AM Approval", "In AM Review")),
	"recommendations_dm": ("Department Manager", ("Waiting DM Approval", "In DM Review")),
	"final_management_result": ("CEO", ("Waiting CEO Approval", "Waiting CEO Review")),
	"order_details_for_orphan_sponsorship_call": ("Relief Coordinator", ("Waiting RC Approval", "In RC Review")),
}


def validate_review_fields(doc, method=None):
	previous = doc.get_doc_before_save()
	# A transition must preserve all notes, even for users holding both roles.
	state = previous.get("workflow_state") if previous else "Draft"
	current = doc.get("workflow_state") or ("Draft" if not previous else None)
	roles = frappe.get_roles()
	for field, (role, states) in REVIEW_FIELDS.items():
		old = previous.get(field) if previous else None
		if (doc.get(field) or "") == (old or ""):
			continue
		if state != current or state not in states or role not in roles:
			frappe.throw(
				_("Only {0} can edit {1} during {2}. Save edits before changing the workflow state.").format(
					_(role), _(doc.meta.get_label(field)), ", ".join(_(s) for s in states)
				),
				frappe.PermissionError,
			)
