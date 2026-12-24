import frappe
from frappe import _
from frappe.model.document import Document

from custom_pr.api.common import default_representatives, sync_follow_up


class PRActivity(Document):
	def before_validate(self):
		default_representatives(self)

	def validate(self):
		if self.follow_up_required and not self.follow_up_date:
			frappe.throw(_("Follow-up Date is required when follow-up is required."))

	def on_update(self):
		sync_follow_up(self)

	def after_delete(self):
		sync_follow_up(self, deleted=True)
