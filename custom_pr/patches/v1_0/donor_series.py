"""Assign permanent sequential IDs to shared Donors without changing their display names."""
import re

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
from frappe.custom.doctype.property_setter.property_setter import make_property_setter
from frappe.model.naming import NamingSeries, make_autoname
from frappe.model.rename_doc import rename_doc

from custom_pr.donor_names import fill_names

SERIES = "DNR-.####"
NUMBERED = re.compile(r"DNR-([0-9]{4,})", re.I)


def configure():
	# Relief Management reimports field:donor_name during fixture sync.
	create_custom_fields({"Donor": [dict(
		fieldname="custom_pr_previous_id", fieldtype="Data", label="Previous Donor ID",
		insert_after="custom_legacy_code", hidden=1, read_only=1, no_copy=1, search_index=1,
	)]}, update=True)
	meta = frappe.get_meta("Donor")
	search = [key.strip() for key in (meta.search_fields or "").split(",") if key.strip()]
	for key in ("donor_name", "custom_arabic_name", "custom_english_name", "custom_pr_previous_id"):
		if key not in search:
			search.append(key)
	for prop, value, kind in (
		("autoname", SERIES, "Data"), ("naming_rule", "Expression (old style)", "Data"),
		("allow_rename", "0", "Check"), ("search_fields", ", ".join(search), "Data"),
	):
		if str(meta.get(prop)) != value:
			make_property_setter("Donor", None, prop, value, kind, for_doctype=True)
	frappe.clear_cache(doctype="Donor")
	if frappe.get_meta("Donor").autoname != SERIES:
		frappe.throw("Donor naming series could not be applied. No records were renamed.")


def migrate_records():
	rows = frappe.get_all("Donor", fields=[
		"name", "donor_name", "custom_arabic_name", "custom_english_name", "custom_pr_previous_id",
	], order_by="creation asc, name asc", limit_page_length=0)
	series = NamingSeries(SERIES)
	highest = max((int(m[1]) for row in rows if (m := NUMBERED.fullmatch(row.name))), default=0)
	if highest > series.get_current_value():
		series.update_counter(highest)

	renamed = 0
	for row in rows:
		# Never let Frappe auto-commit halfway through updating a donor's links.
		# A retry skips completed IDs and reserves their counter values.
		if frappe.flags.in_patch and frappe.db.transaction_writes > frappe.db.MAX_WRITES_PER_TRANSACTION // 2:
			frappe.db.commit()
			print(f"Checkpoint after {renamed} donor renames.")
		old = row.name
		numbered = NUMBERED.fullmatch(old)
		updates = {}
		if not numbered and not row.custom_pr_previous_id:
			updates["custom_pr_previous_id"] = old
		original = (row.donor_name or "").strip() or (old if not numbered else "")
		if not (row.custom_arabic_name or "").strip() and original:
			updates["custom_arabic_name"] = original
		if not row.donor_name and original:
			updates["donor_name"] = original
		previous = row.custom_english_name
		row.update(updates)
		fill_names(row)
		if row.custom_english_name and row.custom_english_name != previous:
			updates["custom_english_name"] = row.custom_english_name
		if updates:
			# Older donors may be missing mandatory State. Never invent an assignment.
			frappe.db.set_value("Donor", old, updates, update_modified=False)
		if numbered:
			continue
		new = make_autoname(SERIES, doctype="Donor")
		rename_doc("Donor", old, new, force=True, merge=False, ignore_permissions=True,
			show_alert=False, rebuild_search=False)
		if frappe.db.get_value("Donor", new, "donor_name") != row.donor_name:
			frappe.throw("Donor display name changed unexpectedly during migration.")
		renamed += 1
	return renamed


def execute():
	configure()
	print(f"Assigned sequential IDs to {migrate_records()} donors.")
