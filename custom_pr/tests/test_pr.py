from importlib import import_module

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import today

from custom_pr.api.donor import get_donor_360
from custom_pr.reporting import aggregate, execute_view


class TestPR(FrappeTestCase):
	def test_access_and_shared_donor(self):
		self.addCleanup(frappe.set_user, "Administrator")
		if not frappe.db.exists("Donor Type", "Individual"):
			frappe.get_doc(dict(doctype="Donor Type", donor_type="Individual")).insert()
		# After setup Frappe promotes the first Desk user if no System Manager exists.
		for role in ("System Manager", "PR User", "PR Director"):
			frappe.get_doc(dict(doctype="User", email=role.split()[1].lower()+"@pr.example.org",
				first_name=role, send_welcome_email=0, roles=[dict(role=role)])).insert()
		user = "user@pr.example.org"
		director = "director@pr.example.org"
		self.assertNotIn("System Manager", frappe.get_roles(user))
		self.assertNotIn("System Manager", frappe.get_roles(director))
		second = frappe.get_doc(dict(doctype="State", state_name="PR Example")).insert()
		first = frappe.get_doc(dict(doctype="State", state_name="PR First")).insert()
		settings = frappe.get_single("PR Settings")
		settings.append("state_access", dict(user=user, state=first.name))
		settings.save()
		rep = frappe.get_doc(dict(doctype="PR Representative", representative_name="أحمد", status="Active")).insert()
		donors = []
		for actor, state in [(director, "Active"), ("Administrator", "Prospect")]:
			frappe.set_user(actor)
			d = frappe.get_doc(dict(doctype="Donor", professional_title="Engineer", donor_name="Test "+state, donor_type="Individual",
				email=state.lower()+"@pr.example.org", custom_state=first.name if state == "Active" else second.name, custom_relationship_status=state, custom_identifier=rep.name)).insert()
			donors.append(d.name)
			self.assertEqual(get_donor_360(d.name)["profile"]["donor_name"], d.donor_name)
		frappe.set_user(director)
		self.assertTrue(set(donors).issubset(frappe.get_list("Donor", pluck="name")))
		for clearance in ("Internal", "Restricted"):
			a = frappe.get_doc(dict(doctype="PR Activity", donor=donors[0], activity_date=today(), activity_type="Visit",
				subject="Test", clearance_level=clearance, follow_up_required=1, follow_up_date=today(),
				follow_up_assigned_to=director)).insert()
			self.assertEqual(a.identifier, rep.name)
			a.save()
			self.assertEqual(frappe.db.count("ToDo", dict(reference_type=a.doctype, reference_name=a.name)), 1)
		task = frappe.get_doc("ToDo", {"reference_type": a.doctype, "reference_name": a.name})
		task.status = "Closed"
		task.save()
		self.assertEqual(a.reload().follow_up_status, "Completed")
		frappe.set_user("Administrator")
		projects = []
		for n in (1, 2):
			# Minimal project fixtures avoid setting up an unrelated chart of accounts.
			project = frappe.get_doc(dict(doctype="Project", name=f"PR-TEST-{n}", project_name=f"PR-TEST-{n}"))
			project.db_insert()
			projects.append(dict(project=project.name, currency="USD", estimated_amount=n))
		frappe.set_user(director)
		interest = frappe.get_doc(dict(doctype="PR Interest", donor=donors[0], date=today(), projects=projects)).insert()
		self.assertEqual(len(execute_view("interest", "project", {"donor": donors[0]})[1]), 2)
		d = frappe.get_doc("Donor", donors[0])
		d.custom_identifier = None
		d.professional_title = "Updated"
		d.save()
		self.assertEqual(a.reload().identifier, rep.name)
		self.assertEqual(interest.reload().identifier, rep.name)
		frappe.set_user(user)
		self.assertEqual(set(donors) & set(frappe.get_list("Donor", pluck="name")), {donors[0]})
		self.assertFalse(frappe.has_permission("Donor", doc=donors[1]))
		self.assertFalse(frappe.has_permission("PR Activity", doc=a.name))
		self.assertRaises(frappe.PermissionError, get_donor_360, donors[1])
		result = get_donor_360(donors[0])
		self.assertEqual(result["profile"]["professional_title"], "Updated")
		self.assertEqual(result["summary"]["activity_count"], 1)
		self.assertNotIn("donations_by_currency", result["summary"])
		self.assertRaises(frappe.PermissionError, execute_view, "donation", "month")
		self.assertEqual(len(execute_view("activity", "donor", {"donor": donors[0]})[1]), 1)
		frappe.set_user("Administrator")
		settings.state_access = []
		settings.save()
		frappe.set_user(user)
		self.assertFalse(frappe.get_list("Donor"))
		self.assertFalse(frappe.get_list("PR Activity"))
		self.assertFalse(frappe.get_list("PR Interest"))
		from custom_pr.workspace import sidebar, desktop_page
		page = next(p for p in sidebar()["pages"] if p.name == "PR")
		self.assertEqual(len(frappe.parse_json(page.content)), 2)
		items = desktop_page(frappe.as_json(page))["shortcuts"]["items"]
		self.assertEqual([i["link_to"] for i in items], ["Donor", "PR Donation Entry"])
		language = frappe.local.lang
		try:
			frappe.local.lang = "ar"
			blocks = frappe.parse_json(page.content)
			labels = [frappe._(b["data"]["shortcut_name"]) for b in blocks]
			self.assertNotEqual(labels, ["Donors", "Donation Entry"])
			localized = desktop_page(frappe.as_json(page))["shortcuts"]["items"]
			self.assertEqual([item["label"] for item in localized], labels)
		finally:
			frappe.local.lang = language
		self.assertTrue(frappe.has_permission("PR Donation Entry", "create"))

		frappe.set_user("Administrator")
		state = second
		settings.access_basis = "State"
		settings.append("state_access", dict(user=user, state=state.name))
		settings.save()
		frappe.set_user(user)
		self.assertEqual(set(donors) & set(frappe.get_list("Donor", pluck="name")), {donors[1]})
		self.assertRaises(frappe.PermissionError, get_donor_360, donors[0])
		self.assertEqual(get_donor_360(donors[1])["profile"]["name"], donors[1])
		self.check_receipts(user, director, donors)
		frappe.set_user("Administrator")
		settings.reload()
		settings.append("state_access", dict(user=user, state=state.name))
		settings.append("state_access", dict(user=user, state=first.name))
		settings.save()
		frappe.set_user(user)
		self.assertTrue(set(donors).issubset(frappe.get_list("Donor", pluck="name")))
		frappe.set_user("Administrator")
		frappe.set_user("Administrator")
		settings.reload()
		frappe.get_doc("User", user).add_roles("Accounts Manager")
		settings.state_access = []
		settings.save()
		frappe.set_user(user)
		self.assertTrue(set(donors).issubset(frappe.get_list("Donor", pluck="name")))

	def check_receipts(self, user, director, donors):
		frappe.set_user("Administrator")
		for dt, values in [
			("Company", dict(name="PR Co", company_name="PR Co", abbr="PRCO", default_currency="USD")),
			("Branch", dict(name="PR Office", custom_company="PR Co")),
			("Account", dict(name="PR Cash", company="PR Co", account_currency="USD")),
			("Mode of Payment", dict(name="PR Cash", enabled=1)),
			("Mode of Payment Account", dict(parent="PR Cash", parenttype="Mode of Payment",
				parentfield="accounts", company="PR Co", default_account="PR Cash")),
		]:
			frappe.get_doc(dict(doctype=dt, **values)).db_insert()
		def receipt(donor):
			return frappe.get_doc(dict(doctype="PR Donation Entry", donor=donor, posting_date=today(),
				company="PR Co", custom_branch="PR Office", mode_of_payment="PR Cash", donation_amount=10))

		other = receipt(donors[1]).insert()
		frappe.set_user(user)
		self.assertRaises(frappe.PermissionError, receipt(donors[0]).insert)
		mine = receipt(donors[1]).insert()
		self.assertEqual(mine.currency, "USD")
		self.assertEqual(mine.owner, user)
		from custom_pr.integrations.donation_entry import validate_receipt
		mapped = frappe.get_doc(dict(doctype="Donation Entry", pr_source=mine.name, donor=mine.donor,
			company=mine.company, custom_branch=mine.custom_branch, payments=[dict(
				mode_of_payment=mine.mode_of_payment, donation_amount=mine.donation_amount, currency=mine.currency)]))
		validate_receipt(mapped)
		mapped.payments[0].donation_amount = 50
		self.assertRaises(frappe.ValidationError, validate_receipt, mapped)
		self.assertTrue(frappe.has_permission(mine.doctype, doc=mine))
		self.assertFalse(frappe.has_permission(other.doctype, doc=other))
		self.assertEqual(frappe.get_list(mine.doctype, pluck="name"), [mine.name])
		from custom_pr.permissions import restricted, donation_query
		self.assertEqual(donation_query(), "1=0")
		self.assertFalse(restricted(frappe._dict(doctype="Donation Entry", owner=user, donor=donors[1])))
		frappe.set_user("Administrator")
		current = frappe.get_single("PR Settings")
		current.state_access = []
		current.save()
		frappe.set_user(user)
		self.assertFalse(frappe.get_list(mine.doctype))
		self.assertFalse(frappe.has_permission(mine.doctype, doc=mine))
		frappe.set_user(director)
		self.assertTrue(frappe.has_permission(mine.doctype, doc=mine))

	def test_state_required_on_insert_and_update(self):
		values = dict(doctype="Donor", donor_name="PR Required State",
			professional_title="Engineer", email="required-state@pr.example.org")
		with self.assertRaisesRegex(frappe.MandatoryError, "custom_state"):
			frappe.get_doc(values.copy()).insert()
		state = frappe.get_doc(dict(doctype="State", state_name="PR Required")).insert()
		doc = frappe.get_doc(dict(values, custom_state=state.name)).insert()
		doc.custom_state = None
		with self.assertRaisesRegex(frappe.MandatoryError, "custom_state"):
			doc.save()

	def test_legacy_donor_names(self):
		from custom_pr.donor_names import fill_names
		for original, arabic, english, expected in [
			("أحمد حسن", None, None, "Ahmad Hassan"),
			("Layla Hassan", None, "", "Layla Hassan"),
			("أحمد حسن", "أحمد حسن", "Ahmed Hassan", "Ahmed Hassan"),
			("أحمد حسن", None, "أحمد حسن", "Ahmad Hassan"),
			("أحمد حسن", None, "Ahmed حسن", "Ahmed Hassan"),
		]:
			doc = frappe._dict(donor_name=original, custom_arabic_name=arabic, custom_english_name=english)
			fill_names(doc)
			self.assertEqual(doc.custom_english_name, expected)
			self.assertEqual(doc.donor_name, original)

	def test_account_membership(self):
		from unittest.mock import patch
		from custom_pr.permissions import check_account_rows

		original = frappe._dict(custom_accounts=[frappe._dict(name="A")])
		doc = frappe._dict(get_doc_before_save=lambda: original)
		with patch("frappe.get_roles", return_value=["PR Director"]):
			doc.custom_accounts = original.custom_accounts
			check_account_rows(doc)
			for names in ([], ["A", "B"], ["B"]):
				doc.custom_accounts = [frappe._dict(name=name) for name in names]
				self.assertRaises(frappe.PermissionError, check_account_rows, doc)
		with patch("frappe.get_roles", return_value=["Accounts Manager"]):
			check_account_rows(doc)
			doc.custom_accounts = []
			check_account_rows(doc)

	def test_reports(self):
		reports = frappe.get_all("Report", filters={"module": "Custom PR"}, pluck="name")
		self.assertEqual(len(reports), 30)
		for name in reports:
			with self.subTest(name=name):
				key = frappe.scrub(name)
				columns, rows, *_ = import_module(f"custom_pr.custom_pr.report.{key}.{key}").execute()
				self.assertTrue(columns)

	def test_migration(self):
		from tempfile import TemporaryDirectory
		from unittest.mock import patch
		from custom_pr.patches.v1_0.migrate_donor_representatives import execute

		if not frappe.get_meta("Donor").has_field("reference_name"):
			self.skipTest("Legacy reference field absent")
		state = frappe.get_doc(dict(doctype="State", state_name="PR Migration State")).insert()
		ids = []
		for idx, label in enumerate(("Example Unique", "Ambiguous", "Ambiguous")):
			doc = frappe.get_doc(dict(doctype="Donor", donor_name=f"PR Migration {idx}", custom_state=state.name,
				professional_title="Engineer", email=f"test{idx}@pr.example.org", reference_name=label))
			doc.insert()
			ids.append(doc.name)
		with TemporaryDirectory() as folder, patch("frappe.get_site_path", return_value=folder):
			self.assertGreaterEqual(execute(dry_run=True)["proposed_links"], 1)
			self.assertFalse(frappe.db.get_value("Donor", ids[0], "custom_identifier"))
			self.assertGreaterEqual(execute()["identifier_links_migrated"], 1)
			self.assertTrue(frappe.db.get_value("Donor", ids[0], "custom_identifier"))
			self.assertFalse(frappe.db.get_value("Donor", ids[1], "custom_identifier"))
			self.assertEqual(execute()["identifier_links_migrated"], 0)

	def test_cards(self):
		from frappe.desk.doctype.number_card.number_card import get_result
		ws = frappe.get_doc("Workspace", "PR")
		self.assertEqual(len(ws.number_cards), 13)
		for card in ws.number_cards:
			doc = frappe.get_doc("Number Card", card.number_card_name)
			self.assertGreaterEqual(get_result(doc.as_dict(), doc.filters_json), 0)

	def test_workspace_and_donor_layout(self):
		from custom_pr.patches.rename_workspace import execute

		execute()
		ws = frappe.get_doc("Workspace", "PR")
		self.assertEqual((ws.title, ws.label), ("PR", "PR"))
		headings = [b["data"]["text"] for b in frappe.parse_json(ws.content) if b["type"] == "header"]
		self.assertIn("Today’s follow-ups", headings[-3])
		self.assertIn("Donor base and monthly activity", headings[-2])
		self.assertIn("Reports and tools", headings[-1])
		self.assertFalse(frappe.db.exists("Workspace", {"module": "Custom PR", "name": "Custom PR"}))
		self.assertEqual(len(ws.charts), 2)
		for chart in ws.charts:
			doc = frappe.get_doc("Dashboard Chart", chart.chart_name)
			self.assertEqual(doc.chart_type, "Report")
			self.assertTrue(doc.use_report_chart)
			self.assertTrue(frappe.db.exists("Report", doc.report_name))
		tabs = {}
		current = "Details"
		for field in frappe.get_meta("Donor").fields:
			if field.fieldtype == "Tab Break":
				current = field.label
			tabs[field.fieldname] = current
		self.assertEqual(tabs["donor_name"], "Details")
		self.assertEqual(tabs["custom_state"], "Details")
		meta = frappe.get_meta("Donor")
		state = meta.get_field("custom_state")
		self.assertEqual((state.fieldtype, state.options), ("Link", "State"))
		self.assertEqual(state.idx, meta.get_field("donor_type").idx + 1)
		self.assertTrue(state.in_standard_filter and state.in_list_view)
		self.assertFalse(state.hidden)
		self.assertTrue(state.reqd)
		self.assertNotIn("Donor profile", tabs.values())
		for key in ("custom_arabic_name", "custom_english_name", "custom_birth_date", "custom_industry"):
			self.assertEqual(tabs[key], "Details")
		self.assertEqual(tabs["custom_mobile"], "Contact and location")
		self.assertEqual(tabs["email"], "Contact and location")
		self.assertTrue(meta.get_field("address_contacts").hidden)
		self.assertEqual(meta.get_field("custom_contact_address").idx, meta.get_field("custom_city").idx + 1)
		self.assertLess(meta.get_field("custom_contact_address").idx, meta.get_field("custom_pr_address_col").idx)
		for key in ("address_contacts", "address_html", "contact_html", "custom_contact_address"):
			self.assertEqual(tabs[key], "Contact and location")
		mandoub = "custom_mandoub" if meta.has_field("custom_mandoub") else "custom_collector"
		self.assertEqual(meta.get_field("custom_accounts").idx, meta.get_field(mandoub).idx + 1)
		self.assertLess(meta.get_field("reference_phone").idx, meta.get_field("custom_accounts_section").idx)
		self.assertEqual(tabs["custom_identifier"], "Relationship")
		self.assertEqual(frappe.get_meta("Donor").get_field("custom_pr_notes").permlevel, 8)

	def test_monthly_chart_includes_empty_months(self):
		filters = dict(from_date="2025-11-01", to_date="2026-04-01", donor="missing-test-donor")
		_, rows, _, chart = execute_view("activity", "month", filters)
		self.assertEqual(len(rows), 6)
		self.assertEqual(rows[2].month, "2026-01")
		self.assertEqual(chart["data"]["datasets"][0]["values"], [0] * 6)

	def test_currency_groups(self):
		rows = [frappe._dict(name="D1", currency=c, donation_amount=a) for c, a in [("USD", 10), ("USD", 12), ("LBP", 100)]]
		totals = aggregate(rows, ["currency"], True)
		self.assertEqual([(r.record_count, r.donation_amount) for r in totals], [(1, 22), (1, 100)])

	def test_install_refreshes_stale_module_map(self):
		from custom_pr.install import prepare_module_map

		previous = frappe.local.app_modules
		try:
			frappe.local.app_modules = {k: v for k, v in previous.items() if k != "custom_pr"}
			prepare_module_map()
			self.assertIn("custom_pr", frappe.local.app_modules["custom_pr"])
			self.assertEqual(frappe.local.module_app["custom_pr"], "custom_pr")
		finally:
			frappe.local.app_modules = previous

	def test_representative_link_targets(self):
		from custom_pr.install import require_pr_schema

		require_pr_schema()
		for dt, prefix in (("Donor", "custom_"), ("Donation Entry", "pr_")):
			for key in ("identifier", "collector"):
				field = frappe.get_meta(dt).get_field(prefix + key)
				self.assertEqual((field.fieldtype, field.options), ("Link", "PR Representative"))
