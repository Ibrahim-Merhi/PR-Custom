import frappe
from frappe import _
from frappe.utils import cint

from custom_pr.permissions import _can_view_sensitive


@frappe.whitelist()
def get_donor_360(donor, limit=20, offset=0):
	"""Permission-aware, paginated relationship summary without N+1 queries."""
	frappe.has_permission("Donor", "read", doc=donor, throw=True)
	limit, offset = min(max(cint(limit), 1), 100), max(cint(offset), 0)
	profile = frappe.db.get_value("Donor", donor, ["name", "donor_name", "donor_type", "email", "custom_arabic_name", "custom_identifier", "custom_collector", "custom_relationship_status", "custom_relationship_owner", "custom_center", "custom_last_activity_date", "custom_next_follow_up_date"], as_dict=True)
	if not profile:
		frappe.throw(_("Donor {0} does not exist.").format(donor))
	activity_filters = {"donor": donor}
	if not _can_view_sensitive():
		activity_filters["clearance_level"] = ["in", ["Public", "Internal"]]
	activities = frappe.get_all("PR Activity", filters=activity_filters, fields=["name", "activity_date as date", "activity_type", "subject", "identifier", "collector", "status", "clearance_level"], order_by="activity_date desc, creation desc", start=offset, page_length=limit)
	interests = frappe.db.count("PR Interest", {"donor": donor})
	activity_count = frappe.db.count("PR Activity", activity_filters)
	donations = frappe.db.sql("""
		select p.currency, sum(p.donation_amount) amount, count(distinct d.name) donation_count,
			max(d.posting_date) last_donation_date
		from `tabDonation Entry` d
		join `tabDonation Payment Detail` p on p.parent=d.name and p.parenttype='Donation Entry'
		where d.donor=%s and d.docstatus=1
		group by p.currency order by p.currency
	""", donor, as_dict=True)
	return {"profile": profile, "summary": {"activity_count": activity_count, "interest_count": interests, "donations_by_currency": donations}, "activities": activities, "pagination": {"limit": limit, "offset": offset}}
