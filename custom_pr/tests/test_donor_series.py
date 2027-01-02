import frappe
from frappe.tests.utils import FrappeTestCase

from custom_pr.patches.v1_0.donor_series import migrate_records


class TestDonorSeries(FrappeTestCase):
	def test_existing_and_new_donors(self):
		# Recreate legacy data, including a donor without a state.
		old = "منذر بركة"
		frappe.get_doc(dict(doctype="Donor", name=old, donor_name=old)).db_insert()
		frappe.get_doc(dict(doctype="Donor", name="DNR-9998", donor_name="Already numbered",
			custom_arabic_name="اسم محفوظ")).db_insert()
		links = [
			("Donation Entry", "donor"), ("PR Donation Entry", "donor"),
			("Relief Order Sponsor", "sponsor"), ("PR Activity", "donor"),
		]
		for dt, key in links:
			frappe.get_doc(dict(doctype=dt, name="PR-TEST-REF", **{key: old})).db_insert()
		frappe.get_doc(dict(doctype="Dynamic Link", name="PR-TEST-REF",
			link_doctype="Donor", link_name=old, parenttype="Address", parentfield="links",
			parent="PR-TEST-ADDRESS")).db_insert()

		self.assertEqual(migrate_records(), 1)
		doc = frappe.get_doc("Donor", "DNR-9999")
		self.assertEqual((doc.donor_name, doc.custom_arabic_name, doc.custom_pr_previous_id), (old, old, old))
		self.assertFalse(doc.custom_state)
		self.assertFalse(frappe.db.exists("Donor", old))
		for dt, key in links + [("Dynamic Link", "link_name")]:
			self.assertEqual(frappe.db.get_value(dt, "PR-TEST-REF", key), doc.name)
		self.assertEqual(migrate_records(), 0)
		self.assertEqual(frappe.db.get_value("Donor", "DNR-9998", "custom_arabic_name"), "اسم محفوظ")
		state = frappe.get_doc(dict(doctype="State", state_name="PR Series State")).insert()
		new = frappe.get_doc(dict(doctype="Donor", donor_name="New Series Donor", custom_state=state.name,
			professional_title="Engineer", email="series@pr.example.org")).insert()
		self.assertEqual(new.name, "DNR-10000")

	def test_default_sponsor(self):
		from custom_pr.install import repair_default_sponsor
		from frappe.custom.doctype.property_setter.property_setter import make_property_setter

		legacy = "مؤسسة نماء"
		def reset():
			make_property_setter("Relief Order", "default_sponsor", "default", legacy, "Text")
			frappe.clear_cache(doctype="Relief Order")

		self.addCleanup(frappe.clear_cache, doctype="Relief Order")
		reset()
		repair_default_sponsor()
		self.assertFalse(frappe.get_meta("Relief Order").get_field("default_sponsor").default)
		reset()
		frappe.get_doc(dict(doctype="Donor", name="DNR-8891", donor_name=legacy,
			custom_pr_previous_id=legacy)).db_insert()
		repair_default_sponsor()
		repair_default_sponsor()
		self.assertEqual(frappe.get_meta("Relief Order").get_field("default_sponsor").default, "DNR-8891")
