import frappe
from frappe import _
from frappe.model.document import Document


class PRSettings(Document):
	def validate(self):
		from custom_pr.anonymous import validate_mappings
		validate_mappings(self.anonymous_accounts or [])
		self.access_basis = "State"
		seen = set()
		for row in self.state_access:
			key = row.user, row.state
			if not key[1] or key in seen:
				frappe.throw(_("Row {0} needs a unique user and state.").format(row.idx))
			seen.add(key)
