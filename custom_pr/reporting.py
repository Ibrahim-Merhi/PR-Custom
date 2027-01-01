"""Shared, permission-filtered datasets for PR reports and Donor 360."""
from collections import Counter, defaultdict

import frappe
from frappe import _
from frappe.utils import add_days, add_months, get_first_day, cint, getdate, today


def records(dt, fields, filters=None):
	if not frappe.has_permission(dt, "read"):
		return []
	return frappe.get_list(dt, fields=fields.split(), filters=filters or {}, limit_page_length=0, order_by="name")


def financial_access():
	return frappe.has_permission("Donation Entry", "read") and frappe.has_permission("Donation Entry", "report")


def expand(rows, child, fields):
	if not rows:
		return []
	parents = {r.name: r for r in rows}
	# Child rows inherit access from the permission-filtered parent set.
	children = frappe.get_all(child, fields=["parent", *fields.split()], filters={"parent": ["in", list(parents)],
		"parenttype": "PR Interest" if child == "PR Interest Project" else "Donation Entry"})
	return [frappe._dict({**parents[c.parent], **c}) for c in children]


def donations(filters):
	if not financial_access():
		return []
	rows = records("Donation Entry", "name posting_date donor donor_type pr_identifier pr_collector project custom_branch company approval_status pr_receipt_state", {**filters, "docstatus": 1})
	for r in rows:
		r.update(identifier=r.pr_identifier, collector=r.pr_collector, center=r.custom_branch, date=r.posting_date)
	return expand(rows, "Donation Payment Detail", "currency donation_amount mode_of_payment cost_center")


def operations(dt, filters):
	fields = "name donor donor_type identifier collector center status done_by follow_up_date follow_up_assigned_to follow_up_status follow_up_required"
	rows = records(dt, fields + (" activity_date activity_type subject" if dt == "PR Activity" else " date"), filters)
	for r in rows:
		r.source = dt
		r.date = r.activity_date or r.date
	return rows


def directory():
	rows = records("Donor", "name donor_name donor_type email custom_mobile custom_arabic_name custom_identifier custom_collector custom_center custom_relationship_owner custom_relationship_status custom_pr_collection")
	rows = [r for r in rows if not r.custom_pr_collection]
	for r in rows:
		r.update(donor=r.name, identifier=r.custom_identifier, collector=r.custom_collector, center=r.custom_center)
	return rows


def summarize(rows, activities, interests, payments):
	index = {r.name: r for r in rows}
	counts = Counter(r.donor for r in activities)
	open_interests = Counter(r.donor for r in interests if r.status in ("Active", "Open"))
	by_donor = defaultdict(set)
	projects = defaultdict(set)
	for payment in payments:
		by_donor[payment.donor].add(payment.name)
		if payment.project:
			projects[payment.donor].add(payment.project)
	for r in rows:
		r.donation_count = len(by_donor[r.name])
		r.projects_supported = len(projects[r.name])
		r.activity_count = counts[r.name]
		r.open_interests = open_interests[r.name]
	for r in activities + interests + payments:
		d = index.get(r.donor)
		if not d or r.status == "Cancelled":
			continue
		if r.activity_date and (not d.last_activity or r.activity_date > d.last_activity):
			d.last_activity = r.activity_date
		if r.posting_date and (not d.last_donation_date or r.posting_date > d.last_donation_date):
			d.last_donation_date = r.posting_date
		if r.follow_up_required and r.follow_up_status == "Open" and r.status not in ("Closed", "Converted"):
			if r.follow_up_date and (not d.next_follow_up or r.follow_up_date < d.next_follow_up):
				d.next_follow_up = r.follow_up_date


def aggregate(rows, keys, amount=False):
	groups = {}
	seen = defaultdict(set)
	for row in rows:
		key = tuple(row[k] for k in keys)
		group = groups.setdefault(key, frappe._dict(zip(keys, key)))
		seen[key].add(row.name)
		group.record_count = len(seen[key])
		if amount:
			group.donation_amount = (group.donation_amount or 0) + row.donation_amount
	return list(groups.values())


def matches(row, f):
	for key in ("donor", "donor_type", "identifier", "collector", "project", "priority", "currency", "company",
			"mode_of_payment", "cost_center", "pr_receipt_state", "center", "activity_type", "done_by", "status", "follow_up_status"):
		if f.get(key) and row.get(key) != f[key]:
			return False
	return (not f.from_date or row.date >= getdate(f.from_date)) and (not f.to_date or row.date <= getdate(f.to_date))


def performance(sets, filters):
	result = []
	for role in ("identifier", "collector"):
		for metric, rows in sets.items():
			selected = [r for r in rows if r.get(role) and (not filters.donor or r.donor == filters.donor)]
			money = metric == "Donation Entry"
			for g in aggregate(selected, [role, "currency"] if money else [role], money):
				result.append(frappe._dict(representative=g[role], role=_(role.title()), metric=_(metric),
					record_count=g.record_count, currency=g.currency, donation_amount=g.donation_amount))
	return result


def execute_view(kind, group, filters=None):
	frappe.only_for(["PR Director", "PR User", "PR Officer", "PR Manager", "PR Administrator", "System Manager"])
	f = frappe._dict(filters or {})
	if kind == "donation" or group == "unfunded":
		if not financial_access():
			frappe.throw(_("Accounting report access required."), frappe.PermissionError)
	if kind in ("directory", "performance"):
		rows = directory()
		activities = operations("PR Activity", {"status": ["!=", "Cancelled"]})
		interests = operations("PR Interest", {"status": ["in", ["Open", "Active"]]})
		payments = donations({})
		if kind == "performance":
			rows = performance({"Donor": rows, "PR Activity": activities, "Open Interests": interests, "Donation Entry": payments}, f)
			return columns("representative role metric record_count currency donation_amount"), rows
		summarize(rows, activities, interests, payments)
		if group == "unfunded":
			rows = [r for r in rows if not r.last_donation_date]
		if group == "stale":
			cutoff = getdate(add_days(today(), -max(1, cint(f.days or 90))))
			rows = [r for r in rows if not r.last_activity or r.last_activity < cutoff]
		keys = "donor donor_name custom_arabic_name donor_type identifier collector center custom_relationship_status custom_relationship_owner custom_mobile email activity_count open_interests last_activity last_donation_date next_follow_up"
		if group == "summary":
			keys = "donor donor_name activity_count open_interests last_activity next_follow_up"
			if financial_access():
				keys += " donation_count projects_supported last_donation_date"
		elif group == "engagement":
			keys = "donor custom_relationship_status custom_relationship_owner activity_count open_interests last_activity next_follow_up"
			rows.sort(key=lambda r: r.activity_count, reverse=True)
		if not financial_access():
			keys = keys.replace(" last_donation_date", "")
	elif kind == "follow":
		rows = []
		for dt in ("PR Activity", "PR Interest"):
			for r in operations(dt, {"follow_up_required": 1, "status": ["not in", ["Closed", "Converted", "Cancelled"]]}):
				r.date = r.follow_up_date
				if not r.date or r.follow_up_status != ("Completed" if group == "completed" else "Open"):
					continue
				if group == "mine" and r.follow_up_assigned_to != frappe.session.user:
					continue
				if group == "overdue" and r.date >= getdate() or group == "upcoming" and r.date < getdate():
					continue
				rows.append(r)
		keys = "source name date donor follow_up_assigned_to follow_up_status"
	elif kind == "donation":
		rows = donations({})
		keys = "name date donor donor_type identifier collector pr_receipt_state project center cost_center company mode_of_payment currency donation_amount"
	elif kind == "activity":
		rows = operations("PR Activity", {"status": ["!=", "Cancelled"]})
		if group in ("Individual", "Organization"):
			rows = [r for r in rows if r.donor_type == group]
			group = "donor"
		keys = "name date donor donor_type activity_type subject done_by identifier collector center follow_up_date status"
	else:
		rows = expand(operations("PR Interest", {"status": ["in", ["Open", "Active"]]} if group == "open" else {}), "PR Interest Project", "project priority estimated_amount currency")
		keys = "name date donor project priority estimated_amount currency identifier collector center status follow_up_date"
	rows = [row for row in rows if matches(row, f)]
	for r in rows:
		if r.date:
			r.month = str(r.date)[:7]
		for role in ("identifier", "collector"):
			if not r.get(role):
				r[role] = _("Not Recorded")
	if group in ("identifier", "collector", "donor", "project", "month", "center", "activity_type", "done_by"):
		if kind == "donation" or group == "month" or (kind == "activity" and group in ("identifier", "collector", "done_by", "activity_type")):
			fields = [group]
			if kind == "donation":
				if group in ("identifier", "collector"):
					fields.append("donor")
				fields.append("currency")
			rows = aggregate(rows, fields, kind == "donation")
			keys = " ".join(fields) + " record_count" + (" donation_amount" if kind == "donation" else "")
		rows.sort(key=lambda row: str(row.get(group) or ""))
	elif group != "engagement":
		rows.sort(key=lambda row: str(row.date or row.donor))
	if group == "month" and kind == "activity" and f.from_date and f.to_date:
		first, last = get_first_day(f.from_date), get_first_day(f.to_date)
		span = (last.year - first.year) * 12 + last.month - first.month
		if 0 <= span < 120:
			counts = {r.month: r.record_count for r in rows}
			months = [str(add_months(first, i))[:7] for i in range(span + 1)]
			rows = [frappe._dict(month=m, record_count=counts.get(m, 0)) for m in months]
	if group in ("activity_type", "done_by", "month") and kind == "activity":
		labels = [row[group] or _("Not Recorded") for row in rows]
		if group == "month" and len(rows) <= 12:
			labels = [_(getdate(month + "-01").strftime("%b")) for month in labels]
		elif group == "activity_type":
			labels = [_(label) for label in labels]
		chart = {"type": "line" if group == "month" else "bar", "data": {"labels": labels,
			"datasets": [{"name": _("Activity Count"), "values": [row.record_count for row in rows]}]}}
		return columns(keys, kind), rows, None, chart
	return columns(keys, kind), rows


def columns(keys, kind=None):
	links = {"pr_receipt_state": "State", "donor": "Donor", "project": "Project", "center": "Branch", "done_by": "Employee", "representative": "PR Representative",
		"follow_up_assigned_to": "User", "custom_relationship_owner": "User", "company": "Company", "cost_center": "Cost Center",
		"name": {"donation": "Donation Entry", "activity": "PR Activity", "interest": "PR Interest", "follow": "source"}.get(kind)}
	result = []
	for key in keys.split():
		label = key.removeprefix("custom_").replace("_", " ").title()
		if kind == "donation":
			label = {"collector": "Mandoub", "identifier": "Reference Name", "pr_receipt_state": "State"}.get(key, label)
		t = "Data"
		if key in links:
			t = "Dynamic Link" if links[key] == "source" else "Link"
		elif key in ("date", "last_activity", "last_donation_date", "next_follow_up", "follow_up_date"):
			t = "Date"
		elif key in ("donation_amount", "estimated_amount"):
			t = "Currency"
		elif key.endswith("_count") or key in ("open_interests", "projects_supported"):
			t = "Int"
		result.append(dict(fieldname=key, label=_(label), fieldtype=t, options="currency" if t == "Currency" else links.get(key), width=155))
	return result
