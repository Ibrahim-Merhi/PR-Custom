from frappe import _


def get_dashboard_data(data):
	data.setdefault("transactions", []).append({"label": _("Public Relations"), "items": ["PR Activity", "PR Interest", "Donation Entry"]})
	data.setdefault("non_standard_fieldnames", {}).update({"Donation Entry": "donor"})
	return data
