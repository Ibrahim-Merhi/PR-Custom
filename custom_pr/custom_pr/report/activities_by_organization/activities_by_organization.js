frappe.query_reports["Activities by Organization"] = {
	filters: [
		{fieldname: "donor", label: __("Donor"), fieldtype: "Link", options: "Donor"},
		{fieldname: "from_date", label: __("From Date"), fieldtype: "Date"},
		{fieldname: "to_date", label: __("To Date"), fieldtype: "Date"},
		{fieldname: "donor_type", label: __("Donor Type"), fieldtype: "Link", options: "Donor Type"},
		{fieldname: "identifier", label: __("Identifier"), fieldtype: "Link", options: "PR Representative"},
		{fieldname: "collector", label: __("Collector"), fieldtype: "Link", options: "PR Representative"},
		{fieldname: "center", label: __("Center"), fieldtype: "Link", options: "Branch"},
		{fieldname: "done_by", label: __("Done By"), fieldtype: "Link", options: "Employee"},
		{fieldname: "activity_type", label: __("Activity Type"), fieldtype: "Data"},
		{fieldname: "status", label: __("Status"), fieldtype: "Data"},
		{fieldname: "follow_up_status", label: __("Follow Up Status"), fieldtype: "Data"}
	]
};
