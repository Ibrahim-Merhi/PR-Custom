frappe.query_reports["Completed Follow-ups"] = {
	filters: [
		{fieldname: "donor", label: __("Donor"), fieldtype: "Link", options: "Donor"},
		{fieldname: "from_date", label: __("From Date"), fieldtype: "Date"},
		{fieldname: "to_date", label: __("To Date"), fieldtype: "Date"},
		{fieldname: "donor_type", label: __("Donor Type"), fieldtype: "Link", options: "Donor Type"},
		{fieldname: "identifier", label: __("Identifier"), fieldtype: "Link", options: "PR Representative"},
		{fieldname: "collector", label: __("Collector"), fieldtype: "Link", options: "PR Representative"},
		{fieldname: "center", label: __("Center"), fieldtype: "Link", options: "Branch"}
	]
};
