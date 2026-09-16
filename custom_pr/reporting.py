import frappe
from frappe import _


def donation_snapshot_report(filters=None, group_field="pr_identifier"):
	filters = frappe._dict(filters or {})
	conditions = ["d.docstatus=1"]
	params = {}
	for field, column in (("from_date", "d.posting_date >="), ("to_date", "d.posting_date <="), ("company", "d.company ="), ("donor", "d.donor ="), ("currency", "p.currency =")):
		if filters.get(field):
			conditions.append(f"{column} %({field})s")
			params[field] = filters[field]
	if filters.get(group_field):
		conditions.append(f"d.{group_field} = %({group_field})s")
		params[group_field] = filters[group_field]
	label = _("Identifier") if group_field == "pr_identifier" else _("Collector")
	columns = [{"fieldname":"representative","label":label,"fieldtype":"Link","options":"PR Representative","width":180},{"fieldname":"donor","label":_("Donor"),"fieldtype":"Link","options":"Donor","width":180},{"fieldname":"donation_count","label":_("Donation Count"),"fieldtype":"Int","width":120},{"fieldname":"donation_amount","label":_("Donation Amount"),"fieldtype":"Currency","options":"currency","width":150},{"fieldname":"currency","label":_("Currency"),"fieldtype":"Link","options":"Currency","width":90},{"fieldname":"last_donation_date","label":_("Last Donation Date"),"fieldtype":"Date","width":120}]
	data = frappe.db.sql(f"""select d.{group_field} representative, d.donor, count(distinct d.name) donation_count, sum(p.donation_amount) donation_amount, p.currency, max(d.posting_date) last_donation_date from `tabDonation Entry` d join `tabDonation Payment Detail` p on p.parent=d.name and p.parenttype='Donation Entry' where {' and '.join(conditions)} group by d.{group_field}, d.donor, p.currency order by donation_amount desc""", params, as_dict=True)
	return columns, data


def activity_summary(filters=None, group_field="identifier"):
	filters = frappe._dict(filters or {})
	conditions, params = ["status != 'Cancelled'"], {}
	for field, column in (("from_date", "activity_date >="), ("to_date", "activity_date <="), ("donor", "donor ="), (group_field, f"{group_field} =")):
		if filters.get(field):
			conditions.append(f"{column} %({field})s"); params[field] = filters[field]
	columns = [{"fieldname":"representative","label":_("Identifier") if group_field == "identifier" else _("Collector"),"fieldtype":"Link","options":"PR Representative","width":180},{"fieldname":"activity_count","label":_("Activity Count"),"fieldtype":"Int"},{"fieldname":"visit_count","label":_("Visit Count"),"fieldtype":"Int"},{"fieldname":"call_count","label":_("Call Count"),"fieldtype":"Int"},{"fieldname":"meeting_count","label":_("Meeting Count"),"fieldtype":"Int"},{"fieldname":"unique_donors","label":_("Unique Donors"),"fieldtype":"Int"},{"fieldname":"last_activity","label":_("Last Activity"),"fieldtype":"Date"}]
	data = frappe.db.sql(f"""select {group_field} representative, count(*) activity_count, sum(activity_type='Visit') visit_count, sum(activity_type='Call') call_count, sum(activity_type='Meeting') meeting_count, count(distinct donor) unique_donors, max(activity_date) last_activity from `tabPR Activity` where {' and '.join(conditions)} group by {group_field} order by activity_count desc""", params, as_dict=True)
	return columns, data
