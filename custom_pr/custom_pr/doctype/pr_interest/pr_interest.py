import frappe
from frappe import _
from frappe.model.document import Document

from custom_pr.api.common import default_representatives, sync_follow_up


class PRInterest(Document):
	def before_validate(self):
		default_representatives(self)

	def validate(self):
		if not self.projects:
			frappe.throw(_("Add at least one project."))
		seen = set()
		for row in self.projects:
			if row.project in seen:
				frappe.throw(_("Project {0} is listed more than once.").format(row.project))
			seen.add(row.project)
			if (row.estimated_amount or 0) < 0:
				frappe.throw(_("Estimated Amount cannot be negative."))
		if self.follow_up_required and not self.follow_up_date:
			frappe.throw(_("Follow-up Date is required when follow-up is required."))

	def on_update(self):
		sync_follow_up(self)

	def on_cancel(self):
		sync_follow_up(self)

	def on_trash(self):
		sync_follow_up(self)
