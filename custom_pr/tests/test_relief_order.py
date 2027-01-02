from unittest import TestCase
from unittest.mock import Mock, patch

import frappe

from custom_pr.integrations.relief_order import REVIEW_FIELDS, validate_review_fields


class TestReliefOrder(TestCase):
	def check_edit(self, role, state, field, allowed, target=None, value="revised", old="original", status=0):
		previous = frappe._dict(workflow_state=state, docstatus=status, **{field: old}) if state else None
		doc = frappe._dict(workflow_state=target or state, docstatus=status, **{field: value})
		doc.get_doc_before_save = lambda: previous
		doc.meta = Mock(get_label=lambda name: name)
		with (
			patch("frappe.get_roles", return_value=[role]),
			patch("frappe.throw", side_effect=frappe.PermissionError),
			patch("custom_pr.integrations.relief_order._", lambda text: text),
		):
			if allowed:
				validate_review_fields(doc)
			else:
				with self.assertRaises(frappe.PermissionError):
					validate_review_fields(doc)

	def test_review_permissions(self):
		for field, (role, states) in REVIEW_FIELDS.items():
			for state in states:
				with self.subTest(field=field, state=state):
					self.check_edit(role, state, field, True)
					self.check_edit("Other", state, field, False, value="")
					self.check_edit(role, "Approved", field, False)
					if state != "Draft":
						self.check_edit(role, "Draft", field, False, target=state)
					self.check_edit(role, state, field, False, target="Approved")
					self.check_edit("Other", state, field, True, target="Approved", value="original")

	def test_creation(self):
		self.check_edit("Relief User", None, "order_details", True)
		self.check_edit("Area Manager", None, "recommendations_am", False)

	def test_sponsorship_call(self):
		field = "order_details_for_orphan_sponsorship_call"
		self.check_edit("Relief User", "Draft", field, False)
		for state in ("Waiting RC Approval", "In RC Review"):
			self.check_edit("Relief Coordinator", state, field, True)
			self.check_edit("Relief User", state, field, False)

	def test_submitted_am_review(self):
		field = "recommendations_am"
		state = "In AM Review"
		self.check_edit("Area Manager", state, field, True, old=None, status=1)
		self.check_edit("Area Manager", state, field, True, status=1)
		self.check_edit("Department Manager", state, field, False, old=None, status=1)
		self.check_edit("Area Manager", state, field, False, target="In DM Review", status=1)
		self.check_edit("Area Manager", "Approved", field, False, old=None, status=1)
