frappe.ui.form.on("Donor", {
	setup(frm) {
		for (const key of ["custom_identifier", "custom_collector"]) {
			frm.set_query(key, () => ({filters: {status: "Active"}}));
		}
	},
	refresh(frm) {
		const roles = ["PR Director", "PR User", "PR Manager", "PR Administrator", "PR Officer", "System Manager"];
		if (frm.is_new() || !frappe.user.has_role(roles)) return;
		for (const dt of ["PR Activity", "PR Interest", "Donation Entry"]) {
			if (frappe.model.can_create(dt)) {
				frm.add_custom_button(__(dt), () => frappe.new_doc(dt, {donor: frm.doc.name}), __("Create"));
			}
		}
		frm.add_custom_button(__("Donor 360"), () => show_pr_profile(frm.doc.name))
			.addClass("btn-primary");
	}
});

async function show_pr_profile(donor) {
	const fetchPage = offset => frappe.xcall("custom_pr.api.donor.get_donor_360", {donor, offset, limit: 8});
	const initial = await fetchPage(0);
	const {profile: p, summary: s} = initial;
	const tabs = [["overview", __("Overview")], ["contact", __("Contact and location")],
		["timeline", __("Timeline")]];
	if (s.donations_by_currency) tabs.push(["giving", __("Donations")]);
	const dialog = new frappe.ui.Dialog({
		title: __("Donor 360"),
		size: "large",
		fields: [{fieldname: "profile", fieldtype: "HTML"}]
	});
	// Frappe 15's form tabs require a Form instance. The dialog uses Desk's Bootstrap tabs.
	const root = dialog.fields_dict.profile.$wrapper;
	const nav = $("<div class='nav nav-tabs mb-4' role='tablist'>").appendTo(root);
	const content = $("<div class='tab-content'>").appendTo(root);
	const sections = {};
	const prefix = "pr-" + Date.now();
	tabs.forEach(([key, label], index) => {
		const id = prefix + "-" + key;
		$("<button type='button' class='nav-link bg-transparent' data-toggle='tab' role='tab'>")
			.attr({id: id + "-link", "data-target": "#" + id, "aria-controls": id, "aria-selected": index === 0 ? "true" : "false"})
			.toggleClass("active", index === 0).text(label).appendTo(nav);
		sections[key] = $("<div class='tab-pane' role='tabpanel'>")
			.attr({id, "aria-labelledby": id + "-link"}).toggleClass("active", index === 0).appendTo(content);
	});
	const panel = key => sections[key];
	const date = value => value ? frappe.datetime.str_to_user(value) : "—";
	const tag = (parent, css, text) => $("<div>").addClass(css).text(text).appendTo(parent);
	function group(parent, title, entries, metric = false) {
		const populated = entries.filter(([, v]) => v != null && v !== "");
		if (!populated.length) return;
		if (title) tag(parent, "font-weight-bold mb-3 mt-2", title);
		const row = $("<div class='row'>").appendTo(parent);
		for (const [label, value] of populated) {
			const col = $("<div class='col-6 mb-3'>").addClass(metric ? "col-md-3" : "col-md-4").appendTo(row);
			const cell = metric ? $("<div class='border rounded p-3 h-100'>").appendTo(col) : col;
			tag(cell, "small text-muted mb-1", label);
			tag(cell, metric ? "h4 mb-0" : "text-break font-weight-medium", value);
		}
	}
	const overview = panel("overview");
	const head = $("<div class='d-flex align-items-center mb-4'>").appendTo(overview);
	const identity = $("<div class='flex-grow-1'>").appendTo(head);
	tag(identity, "h4 mb-1", p.donor_name);
	tag(identity, "text-muted", [p.custom_arabic_name, __(p.donor_type || ""), p.professional_title].filter(Boolean).join(" · "));
	if (p.custom_relationship_status) {
		tag(head, "indicator-pill " + ({Active: "green", Good: "green", "At Risk": "orange", Prospect: "blue"}[p.custom_relationship_status] || "gray"), __(p.custom_relationship_status));
	}
	group(overview, null, [[__("Activities"), s.activity_count], [__("Visits"), s.visits],
		[__("Calls"), s.calls], [__("Interests"), s.interest_count]], true);
	group(overview, __("Key dates"), [[__("First Relationship Date"), date(p.custom_first_relationship_date)],
		[__("Last Activity"), date(s.last_activity)], [__("Next Follow-up"), date(s.next_follow_up)]]);
	group(overview, __("Relationship"), [[__("Relationship Owner"), p.custom_relationship_owner],
		[__("Identifier"), p.custom_identifier], [__("Collector"), p.custom_collector],
		[__("Center / Branch"), p.custom_center], [__("Relationship Type"), p.custom_relationship_type]]);
	group(panel("contact"), __("Contact preferences"), [[__("Mobile"), p.custom_mobile],
		[__("Phone"), p.custom_phone_numper], [__("Email"), p.email], [__("Primary Contact"), p.custom_primary_contact],
		[__("Preferred Language"), p.custom_preferred_language], [__("Preferred Contact Method"), p.custom_preferred_contact_method]]);
	group(panel("contact"), __("Location"), [[__("Country"), p.custom_country], [__("State"), p.custom_state],
		[__("City"), p.custom_city], [__("Contact Address"), p.custom_contact_address]]);
	group(panel("contact"), __("Professional details"), [[__("Organization Type"), p.custom_organization_type],
		[__("Occupation"), p.custom_occupation], [__("Workplace"), p.custom_workplace]]);
	if (!panel("contact").children().length) tag(panel("contact"), "text-muted", __("No contact details recorded."));
	if (s.donations_by_currency) {
		const giving = panel("giving");
		group(giving, __("Submitted donations"), [[__("Donation Count"), s.donation_count],
			[__("Projects Supported"), s.projects_supported], [__("Last Donation Date"), date(s.last_donation_date)]]);
		group(giving, __("Totals by currency"), s.donations_by_currency.map(r => [r.currency, format_currency(r.donation_amount, r.currency)]));
		if (!s.donation_count) tag(giving, "text-muted", __("No submitted donations."));
	}
	function renderTimeline(data) {
		const body = panel("timeline").empty();
		if (!data.timeline.length) tag(body, "text-muted", __("No history recorded."));
		for (const event of data.timeline) {
			const link = $("<a class='d-block py-2 border-bottom'>").appendTo(body);
			link.attr("href", frappe.utils.get_form_link(event.doctype, event.name));
			tag(link, "text-muted small", [date(event.date.slice(0, 10)), __(event.doctype)].join(" · "));
			tag(link, "text-break", event.title || event.name);
		}
		const {limit, offset, more} = data.pagination;
		for (const [label, target] of [[__("Previous"), offset - limit], [__("Next"), offset + limit]]) {
			if (target < 0 || (target > offset && !more)) continue;
			$("<button type='button' class='btn btn-default btn-sm m-1'>").text(label).on("click", async () => {
				body.find("button").prop("disabled", true);
				try { renderTimeline(await fetchPage(target)); }
				finally { body.find("button").prop("disabled", false); }
			}).appendTo(body);
		}
	}
	renderTimeline(initial);
	dialog.show();
}
