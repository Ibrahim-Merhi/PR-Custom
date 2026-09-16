import frappe
from frappe import _
from frappe.model.document import Document


class PRRepresentative(Document):
	def validate(self):
		self.representative_name = " ".join((self.representative_name or "").split())
		if not self.representative_name:
			frappe.throw(_("Name is required."))
		duplicate = frappe.db.exists("PR Representative", {"representative_name": self.representative_name, "name": ["!=", self.name or ""]})
		if duplicate:
			frappe.throw(_("A representative with this exact name already exists: {0}").format(duplicate))
