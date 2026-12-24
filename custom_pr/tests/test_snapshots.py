from unittest.mock import patch

from frappe.tests.utils import FrappeTestCase

from custom_pr.api.common import default_representatives
from custom_pr.integrations.donation_entry import apply_representative_defaults


class TestRepresentativeSnapshots(FrappeTestCase):
	@patch("frappe.db.get_value")
	def test_blank_and_saved_snapshots(self, lookup):
		for new, value in [(False, None), (True, "")]:
			doc = type("Doc", (), {"is_new": lambda self: new, "donor": "D", "identifier": value,
				"collector": value, "pr_identifier": value, "pr_collector": value})()
			default_representatives(doc)
			apply_representative_defaults(doc)
			lookup.assert_not_called()


	@patch("frappe.db.get_value", return_value={"custom_identifier": "PRR-00001", "custom_collector": "PRR-00002"})
	def test_activity_defaults_do_not_overwrite(self, get_value):
		doc = type("Doc", (), {"is_new": lambda self: True, "donor": "donor@example.com", "identifier": "MANUAL", "collector": None})()
		default_representatives(doc)
		self.assertEqual(doc.identifier, "MANUAL")
		self.assertEqual(doc.collector, "PRR-00002")

	@patch("frappe.db.get_value", return_value={"custom_identifier": "PRR-00001", "custom_collector": "PRR-00002"})
	def test_donation_defaults_do_not_overwrite(self, get_value):
		doc = type("Doc", (), {"is_new": lambda self: True, "donor": "donor@example.com", "pr_identifier": None, "pr_collector": "MANUAL"})()
		apply_representative_defaults(doc)
		self.assertEqual(doc.pr_identifier, "PRR-00001")
		self.assertEqual(doc.pr_collector, "MANUAL")

	@patch("frappe.db.get_value", side_effect=[
		{"custom_identifier": "A", "custom_collector": "X"},
		{"custom_identifier": "B", "custom_collector": "Y"},
	])
	def test_activity_and_interest_historical_snapshots(self, get_value):
		activity_1 = type("Doc", (), {"is_new": lambda self: True, "donor": "DONOR", "identifier": None, "collector": None})()
		default_representatives(activity_1)
		activity_2 = type("Doc", (), {"is_new": lambda self: True, "donor": "DONOR", "identifier": None, "collector": None})()
		default_representatives(activity_2)
		self.assertEqual((activity_1.identifier, activity_1.collector), ("A", "X"))
		self.assertEqual((activity_2.identifier, activity_2.collector), ("B", "Y"))

	@patch("frappe.db.get_value", side_effect=[
		{"custom_identifier": "A", "custom_collector": "X"},
		{"custom_identifier": "B", "custom_collector": "Y"},
	])
	def test_donation_historical_snapshots(self, get_value):
		donation_1 = type("Doc", (), {"is_new": lambda self: True, "donor": "DONOR", "pr_identifier": None, "pr_collector": None})()
		apply_representative_defaults(donation_1)
		donation_2 = type("Doc", (), {"is_new": lambda self: True, "donor": "DONOR", "pr_identifier": None, "pr_collector": None})()
		apply_representative_defaults(donation_2)
		self.assertEqual((donation_1.pr_identifier, donation_1.pr_collector), ("A", "X"))
		self.assertEqual((donation_2.pr_identifier, donation_2.pr_collector), ("B", "Y"))
