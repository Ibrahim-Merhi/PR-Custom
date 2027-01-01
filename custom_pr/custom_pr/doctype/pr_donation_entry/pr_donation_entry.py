import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt
from custom_pr.anonymous import NAMED, prepare
from accounting_custom.accounting.branch import validate_accounting_payment_branch
from accounting_custom.accounting.donation_gl import get_mode_of_payment_currency


def check_selection(dt, name):
	if not name or not (frappe.has_permission(dt, "select", doc=name) or frappe.has_permission(dt, "read", doc=name)):
		frappe.throw(_("You cannot select this {0}.").format(dt), frappe.PermissionError)


@frappe.whitelist()
def payment_currency(company, mode_of_payment):
	for dt, name in (("Company", company), ("Mode of Payment", mode_of_payment)):
		check_selection(dt, name)
	return get_mode_of_payment_currency(mode_of_payment, company)


class PRDonationEntry(Document):
	def before_insert(self):
		self.owner = frappe.session.user

	def validate(self):
		if not self.is_new():
			frappe.throw(_("A recorded PR receipt cannot be edited."))
		prepare(self)
		frappe.has_permission("Donor", "read", doc=self.donor, throw=True)
		check_selection("Branch", self.custom_branch)
		validate_accounting_payment_branch(self)
		if self.donation_type == NAMED:
			self.donor_name = frappe.db.get_value("Donor", self.donor, "donor_name")
		self.currency = payment_currency(self.company, self.mode_of_payment)
		if flt(self.donation_amount) <= 0:
			frappe.throw(_("Enter a positive donation amount."))
