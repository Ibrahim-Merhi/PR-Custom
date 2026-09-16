import csv
import json
import os

import frappe
from frappe.utils import cint


IDENTIFIER_COLUMNS = {"Name (E)", "Name (ع)", "Code"}
INDIVIDUAL_COLUMNS = {"Name (E)", "Name (ع)", "Code", "Primary Identifier - Code"}


def _text(value):
	return " ".join((value or "").replace("\u00a0", " ").split())


def _rows(path, required):
	with open(path, encoding="utf-8-sig", newline="") as source:
		reader = csv.DictReader(source, delimiter="\t")
		missing = required.difference(reader.fieldnames or [])
		if missing:
			frappe.throw(f"Missing columns in {path}: {', '.join(sorted(missing))}")
		return [{key: _text(value) for key, value in row.items()} for row in reader]


def _representatives(path, dry_run, report):
	seen_codes = set()
	for row in _rows(path, IDENTIFIER_COLUMNS):
		code = row["Code"]
		if not code or code in seen_codes:
			report["identifier_errors"].append({"code": code, "reason": "missing or duplicate code"})
			continue
		seen_codes.add(code)
		existing = frappe.db.get_value("PR Representative", {"legacy_code": code}, "name")
		if not existing:
			# Exact-only fallback links representatives created by the earlier donor migration.
			for candidate in (row["Name (ع)"], row["Name (E)"]):
				if candidate:
					existing = frappe.db.get_value("PR Representative", {"representative_name": candidate}, "name")
					if existing:
						break
		values = {
			"representative_name": row["Name (ع)"] or row["Name (E)"] or code,
			"english_name": row["Name (E)"], "arabic_name": row["Name (ع)"],
			"legacy_code": code, "status": "Active",
		}
		if dry_run:
			report["identifiers_to_update" if existing else "identifiers_to_create"] += 1
		elif existing:
			frappe.db.set_value("PR Representative", existing, values, update_modified=False)
			report["identifiers_updated"] += 1
		else:
			frappe.get_doc({"doctype": "PR Representative", **values}).insert(ignore_permissions=True)
			report["identifiers_created"] += 1


def _donors(path, donor_type, dry_run, report):
	rows = _rows(path, INDIVIDUAL_COLUMNS)
	name_counts = {}
	for source in rows:
		base_name = source["Name (ع)"] or source["Name (E)"] or source["Code"]
		name_counts[base_name] = name_counts.get(base_name, 0) + 1
	seen_codes = set()
	for row in rows:
		code = row["Code"]
		if not code or code in seen_codes:
			report["donor_errors"].append({"code": code, "reason": "missing or duplicate code"})
			continue
		seen_codes.add(code)
		base_name = row["Name (ع)"] or row["Name (E)"] or code
		# Donor.donor_name is unique. Preserve distinct same-name people by code;
		# never collapse them merely because their display names match.
		name = f"{base_name} [{code}]" if name_counts[base_name] > 1 else base_name
		existing = frappe.db.get_value("Donor", {"custom_legacy_code": code}, "name")
		if not existing and name_counts[base_name] == 1:
			# Exact name only. Never merge on phone/email because shared values exist in legacy data.
			existing = frappe.db.get_value("Donor", {"donor_name": name}, "name")
			if existing:
				existing_code = frappe.db.get_value("Donor", existing, "custom_legacy_code")
				if existing_code and existing_code != code:
					existing = None
					name = f"{base_name} [{code}]"
		identifier = None
		identifier_code = row.get("Primary Identifier - Code")
		if identifier_code:
			identifier = frappe.db.get_value("PR Representative", {"legacy_code": identifier_code}, "name")
			if not identifier:
				report["unmapped_identifier_codes"].setdefault(identifier_code, 0)
				report["unmapped_identifier_codes"][identifier_code] += 1
		values = {
			"donor_name": name, "donor_type": donor_type,
			"custom_legacy_code": code, "custom_english_name": row["Name (E)"],
			"custom_arabic_name": row["Name (ع)"], "custom_legacy_center_code": row.get("Center - Code"),
			"custom_legacy_description": row.get("Description (ع)") or row.get("Description (E)"),
			"email": row.get("Contact Email") or None,
			"custom_phone_numper": row.get("Contact Mobile (Normalized)") or row.get("Contact Mobile") or None,
			"custom_contact_address": row.get("Contact Address") or row.get("Home Address"),
			"custom_other_phones": row.get("Other Phones"), "custom_identifier": identifier,
		}
		if dry_run:
			report["donors_to_update" if existing else "donors_to_create"] += 1
		elif existing:
			# Import fills legacy fields and identifier but does not replace current non-empty values.
			doc = frappe.get_doc("Donor", existing)
			for field, value in values.items():
				if value and not doc.get(field):
					doc.set(field, value)
			doc.save(ignore_permissions=True)
			report["donors_updated"] += 1
		else:
			frappe.get_doc({"doctype": "Donor", **values}).insert(ignore_permissions=True)
			report["donors_created"] += 1


@frappe.whitelist()
def import_files(identifier_path, individuals_path, organizations_path=None, dry_run=1):
	dry_run = cint(dry_run)
	report = {key: 0 for key in ("identifiers_to_create", "identifiers_to_update", "identifiers_created", "identifiers_updated", "donors_to_create", "donors_to_update", "donors_created", "donors_updated")}
	report.update({"identifier_errors": [], "donor_errors": [], "unmapped_identifier_codes": {}, "dry_run": bool(dry_run)})
	_representatives(identifier_path, dry_run, report)
	_donors(individuals_path, "افراد", dry_run, report)
	if organizations_path:
		_donors(organizations_path, "مؤسسة / شركة", dry_run, report)
	if not dry_run:
		frappe.db.commit()
	log_dir = frappe.get_site_path("private", "files", "custom_pr_migration")
	os.makedirs(log_dir, exist_ok=True)
	with open(os.path.join(log_dir, "legacy_pr_import.json"), "w", encoding="utf-8") as handle:
		json.dump(report, handle, ensure_ascii=False, indent=2)
	return report
