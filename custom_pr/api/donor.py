from collections import Counter

import frappe
from frappe import _
from frappe.utils import cint

from custom_pr.permissions import PR_ROLES, restricted
from custom_pr.reporting import aggregate, donations, financial_access, operations, records


@frappe.whitelist()
def get_donor_360(donor: str, limit=20, offset=0):
	frappe.only_for(list(PR_ROLES))
	doc = frappe.get_doc("Donor", donor)
	doc.check_permission("read")
	doc.apply_fieldlevel_read_permissions()
	if restricted(doc, frappe.session.user) is False:
		frappe.throw(_("Access denied"), frappe.PermissionError)
	limit, offset = min(max(cint(limit), 1), 100), max(cint(offset), 0)
	profile = {key: doc.get(key) for key in (
		"name", "donor_name", "donor_type", "email", "custom_arabic_name", "custom_english_name", "custom_identifier",
		"custom_collector", "custom_relationship_status", "custom_relationship_owner", "custom_center",
		"custom_mobile", "custom_phone_numper", "image", "professional_title",
		"custom_first_relationship_date", "custom_relationship_type", "custom_city", "custom_country",
		"custom_preferred_language", "custom_preferred_contact_method", "custom_state", "custom_primary_contact",
		"custom_organization_type", "custom_occupation", "custom_workplace", "custom_contact_address")}
	activities = operations("PR Activity", {"donor": donor})
	interests = operations("PR Interest", {"donor": donor})
	payments = donations({"donor": donor})
	events = []

	def event(dt, name, date, title):
		if date:
			events.append(dict(doctype=dt, name=name, date=str(date), title=title))

	for row in activities + interests:
		event(row.source, row.name, row.date, row.subject or _("Interest"))
		if row.follow_up_required:
			event(row.source, row.name, row.follow_up_date, _("Follow-up"))
	for row in {r.name: r for r in payments}.values():
		event("Donation Entry", row.name, row.date, _("Donation"))
	for row in records("Communication", "name creation subject", {"reference_doctype": "Donor", "reference_name": donor}):
		event("Communication", row.name, row.creation, row.subject)
	events.sort(key=lambda e: (e["date"], e["name"]), reverse=True)
	counts = Counter(r.activity_type for r in activities if r.status != "Cancelled")
	summary = dict(activity_count=sum(counts.values()), interest_count=len(interests),
		visits=counts["Visit"], calls=counts["Call"], meetings=counts["Meeting"],
		last_activity=max((r.date for r in activities if r.status == "Completed"), default=None),
		next_follow_up=min((r.follow_up_date for r in activities + interests if r.follow_up_required
			and r.follow_up_status == "Open" and r.status not in ("Cancelled", "Converted", "Closed") and r.follow_up_date), default=None))
	if financial_access():
		summary.update(donations_by_currency=aggregate(payments, ["currency"], True),
			donation_count=len({r.name for r in payments}), projects_supported=len({r.project for r in payments if r.project}),
			last_donation_date=max((r.date for r in payments), default=None))
	return dict(profile=profile, summary=summary, timeline=events[offset:offset + limit],
		pagination=dict(limit=limit, offset=offset, more=len(events) > offset + limit))
