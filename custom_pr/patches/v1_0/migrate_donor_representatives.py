from collections import Counter

import json
import os

import frappe


def _clean(value):
	return " ".join((value or "").split())


def _representative(value, cache, counters):
	cleaned = _clean(value)
	if not cleaned:
		return None
	if cleaned in cache:
		return cache[cleaned]
	existing = frappe.get_all("PR Representative", filters={"representative_name": cleaned}, pluck="name", limit_page_length=2)
	if existing:
		raise ValueError("Existing name requires review")
	doc = frappe.get_doc({"doctype": "PR Representative", "representative_name": cleaned, "status": "Active"})
	doc.insert(ignore_permissions=True)
	cache[cleaned] = doc.name
	counters["representatives_created"] += 1
	return doc.name


def execute(dry_run=False):
	from frappe.utils import cint

	dry_run = cint(dry_run)
	if not frappe.db.exists("DocType", "Donor") or not frappe.db.exists("DocType", "PR Representative"):
		return
	meta = frappe.get_meta("Donor")
	collector_field = "custom_mandoub" if meta.has_field("custom_mandoub") else None
	identifier_field = "reference_name" if meta.has_field("reference_name") else None
	fields = ["name", "custom_identifier", "custom_collector"] + [f for f in (collector_field, identifier_field, "reference") if f and meta.has_field(f)]
	donors = frappe.get_all("Donor", fields=fields, limit_page_length=0)
	stats = {"donors_inspected": len(donors), "collector_values_found": 0, "identifier_values_found": 0, "representatives_created": 0, "collector_links_migrated": 0, "identifier_links_migrated": 0, "unmapped_collector_values": [], "unmapped_identifier_values": []}
	frequencies = Counter(_clean(d.get(f)) for d in donors for f in (collector_field, identifier_field) if f)
	cache = {}
	for donor in donors:
		for source, target, found_key, migrated_key, unmapped_key in (
			(collector_field, "custom_collector", "collector_values_found", "collector_links_migrated", "unmapped_collector_values"),
			(identifier_field, "custom_identifier", "identifier_values_found", "identifier_links_migrated", "unmapped_identifier_values"),
		):
			value = donor.get(source) if source else None
			if not _clean(value):
				continue
			stats[found_key] += 1
			if donor.get(target):
				continue
			if frequencies[_clean(value)] > 1:
				stats[unmapped_key].append({"donor": donor.name, "value": value, "reason": "repeated name"})
				continue
			if dry_run:
				if frappe.db.exists("PR Representative", {"representative_name": _clean(value)}):
					stats[unmapped_key].append({"donor": donor.name, "value": value, "reason": "existing name"})
				else:
					stats["proposed_links"] = stats.get("proposed_links", 0) + 1
				continue
			try:
				representative = _representative(value, cache, stats)
				frappe.db.set_value("Donor", donor.name, target, representative, update_modified=False)
				stats[migrated_key] += 1
			except (ValueError, frappe.ValidationError):
				stats[unmapped_key].append({"donor": donor.name, "value": value})
	log_dir = frappe.get_site_path("private", "files", "custom_pr_migration")
	os.makedirs(log_dir, exist_ok=True)
	path = os.path.join(log_dir, "preview.json" if dry_run else "donor_representatives.json")
	with open(path, "w", encoding="utf-8") as handle:
		json.dump(stats, handle, ensure_ascii=False, indent=2, default=str)
	return stats
