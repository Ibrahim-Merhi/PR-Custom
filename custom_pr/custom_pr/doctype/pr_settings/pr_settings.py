import frappe
from frappe import _
from frappe.model.document import Document


class PRSettings(Document):
	def validate(self):
		self.access_basis = self.access_basis or "Relationship Status"
		seen = set()
		field = "state" if self.access_basis == "State" else "relationship_status"
		for row in self.state_access:
			key = row.user, row.get(field)
			if not key[1] or key in seen:
				frappe.throw(_("Row {0} needs a unique user and access value.").format(row.idx))
			seen.add(key)
