frappe.query_reports["PR Donor Donation History"] = {
	filters: [
		{fieldname: "pr_receipt_state", label: __("State"), fieldtype: "Link", options: "State"},
		{fieldname: "donor", label: __("Donor"), fieldtype: "Link", options: "Donor"},
		{fieldname: "from_date", label: __("From Date"), fieldtype: "Date"},
		{fieldname: "to_date", label: __("To Date"), fieldtype: "Date"},
		{fieldname: "donor_type", label: __("Donor Type"), fieldtype: "Link", options: "Donor Type"},
		{fieldname: "identifier", label: __("Reference Name"), fieldtype: "Link", options: "PR Representative"},
		{fieldname: "collector", label: __("Mandoub"), fieldtype: "Link", options: "PR Representative"},
		{fieldname: "center", label: __("Center"), fieldtype: "Link", options: "Branch"},
		{fieldname: "company", label: __("Company"), fieldtype: "Link", options: "Company"},
		{fieldname: "cost_center", label: __("Cost Center"), fieldtype: "Link", options: "Cost Center"},
		{fieldname: "mode_of_payment", label: __("Mode Of Payment"), fieldtype: "Link", options: "Mode of Payment"},
		{fieldname: "project", label: __("Project"), fieldtype: "Link", options: "Project"},
		{fieldname: "currency", label: __("Currency"), fieldtype: "Link", options: "Currency"}
	]
};
