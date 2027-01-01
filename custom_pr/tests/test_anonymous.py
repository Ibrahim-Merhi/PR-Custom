import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import today
from custom_pr.anonymous import MALE, FEMALE, create_shared_donor
from custom_pr.integrations.donation_entry import validate_receipt


class TestAnonymous(FrappeTestCase):
	def setUp(self):
		self.addCleanup(frappe.db.rollback)
		self.addCleanup(frappe.set_user, "Administrator")
		for dt, values in [
			("Company", dict(name="Anon Co", company_name="Anon Co", abbr="ANCO", default_currency="USD")),
			("Branch", dict(name="Anon Office", custom_company="Anon Co")),
			("Account", dict(name="Anon Cash", company="Anon Co", account_currency="USD")),
			("Mode of Payment", dict(name="Anon Cash", enabled=1)),
			("Mode of Payment Account", dict(parent="Anon Cash", parenttype="Mode of Payment",
				parentfield="accounts", company="Anon Co", default_account="Anon Cash")),
		]:
			frappe.get_doc(dict(doctype=dt, **values)).db_insert()
		self.state = frappe.get_doc(dict(doctype="State", state_name="Anon State")).insert().name
		self.rep = frappe.get_doc(dict(doctype="PR Representative", representative_name="Test Mandoub",
			status="Active", state=self.state, phone_number="03000001")).insert().name
		self.ref = frappe.get_doc(dict(doctype="PR Representative", representative_name="Test Reference",
			status="Active", phone_number="03000002")).insert().name
		self.parties = {kind: create_shared_donor("Anon Co", self.state, kind, "Anon Cash")
			for kind in (MALE, FEMALE)}

	def receipt(self, **changes):
		fields = dict(doctype="PR Donation Entry", company="Anon Co", custom_branch="Anon Office",
			posting_date=today(), donation_type=MALE, mandoub=self.rep, reference_name=self.ref,
			alias_name="ن.ح", mode_of_payment="Anon Cash", donation_amount=50)
		return frappe.get_doc({**fields, **changes}).insert()

	def test_account_and_print(self):
		total = frappe.db.count("Donor")
		for kind, show in [(MALE, 0), (FEMALE, 1), (MALE, 1)]:
			d = self.receipt(donation_type=kind, show_alias=show, reference_phone="forged").reload()
			self.assertEqual(d.donor, self.parties[kind])
			self.assertEqual(d.state, self.state)
			self.assertEqual(d.reference_phone, "03000002")
			expected = kind + (" (ن.ح)" if show else "")
			self.assertEqual(d.donor_name, expected)
			mapped = frappe.get_doc(dict(doctype="Donation Entry", pr_source=d.name, donor=d.donor,
				company=d.company, custom_branch=d.custom_branch, payments=[dict(
					mode_of_payment=d.mode_of_payment, donation_amount=d.donation_amount, currency=d.currency)]))
			validate_receipt(mapped)
			self.assertEqual((mapped.pr_collector, mapped.pr_identifier), (self.rep, self.ref))
			self.assertEqual(mapped.is_anonymous_female, int(kind == FEMALE))
			mapped.run_method("before_print", frappe._dict())
			self.assertEqual(mapped.donor_name, expected)
			self.assertFalse(mapped.donor or mapped.pr_collector or mapped.pr_identifier)
		self.assertEqual(frappe.db.count("Donor"), total)

	def test_configuration(self):
		self.assertRaises(frappe.ValidationError, create_shared_donor, "Anon Co", self.state, MALE, "Anon Cash")
		party = frappe.get_doc("Donor", self.parties[MALE])
		party.custom_pr_collection = FEMALE
		self.assertRaises(frappe.ValidationError, party.save)
		frappe.db.delete("PR Anonymous Account", {"donor": self.parties[MALE]})
		self.assertRaises(frappe.ValidationError, self.receipt)

	def test_invalid_and_optional_fields(self):
		self.assertRaises(frappe.ValidationError, self.receipt, mandoub=None)
		self.assertRaises(frappe.ValidationError, self.receipt, alias_name="", show_alias=1)
		self.assertRaises(frappe.ValidationError, self.receipt, alias_name="<script>")
		self.assertRaises(frappe.ValidationError, self.receipt, donation_type="Named Donor", donor=self.parties[MALE])
		entry = self.receipt(reference_name=None, alias_name=None)
		self.assertFalse(entry.reference_phone)
		frappe.db.set_value("PR Representative", self.rep, "status", "Inactive")
		self.assertRaises(frappe.ValidationError, self.receipt)
