frappe.query_reports["Donors Without Recent Activity"] = {
	filters: [
		{fieldname: "donor", label: __("Donor"), fieldtype: "Link", options: "Donor"},
		{fieldname: "donor_type", label: __("Donor Type"), fieldtype: "Link", options: "Donor Type"},
		{fieldname: "identifier", label: __("Identifier"), fieldtype: "Link", options: "PR Representative"},
		{fieldname: "collector", label: __("Collector"), fieldtype: "Link", options: "PR Representative"},
		{fieldname: "center", label: __("Center"), fieldtype: "Link", options: "Branch"},
		{fieldname: "days", label: __("Days"), fieldtype: "Int"}
	]
};
