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
		self.update_donor_dates()

	def on_cancel(self):
		sync_follow_up(self)
		self.update_donor_dates()

	def on_trash(self):
		sync_follow_up(self)

	def update_donor_dates(self):
		latest = frappe.db.get_value("PR Activity", {"donor": self.donor, "status": "Completed", "name": ["!=", self.name] if self.status != "Completed" else ["!=", ""]}, "max(activity_date)")
		if self.status == "Completed" and (not latest or self.activity_date > latest):
			latest = self.activity_date
		frappe.db.set_value("Donor", self.donor, "custom_last_activity_date", latest, update_modified=False)
