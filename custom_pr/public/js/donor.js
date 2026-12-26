frappe.ui.form.on("Donor", {
	setup(frm) {
		frappe.require("/assets/custom_pr/css/donor_360.css");
		for (const key of ["custom_identifier", "custom_collector"]) {
			frm.set_query(key, () => ({filters: {status: "Active"}}));
		}
	},
	onload(frm) {
		frappe.pr_donor_names.fill(frm.doc);
	},
	custom_arabic_name(frm) {
		const value = frm.doc.custom_arabic_name;
		if (frm.is_new()) frm.set_value("donor_name", value);
		if (value && !frm.doc.custom_english_name) {
			return frm.set_value("custom_english_name", frappe.pr_donor_names.suggest(value));
		}
	},
	custom_english_name(frm) {
		const value = frm.doc.custom_english_name;
		if (!frappe.pr_donor_names.hasArabic(value)) return;
		if (!frm.doc.custom_arabic_name) frm.set_value("custom_arabic_name", value);
		return frm.set_value("custom_english_name", frappe.pr_donor_names.suggest(value));
	},
	validate(frm) {
		frappe.pr_donor_names.fill(frm.doc);
		if (frm.is_new() && frm.doc.custom_arabic_name) frm.doc.donor_name = frm.doc.custom_arabic_name;
	},
	refresh(frm) {
		frm.toggle_display(["donor_name", "address_contacts", "address_html", "contact_html"], false);
		frm.toggle_reqd("custom_arabic_name", frm.is_new());
		const accounts = frm.fields_dict.custom_accounts;
		if (accounts && !frappe.user_roles.includes("Accounts Manager")) {
			accounts.df.cannot_add_rows = true;
			accounts.df.cannot_delete_rows = true;
			accounts.refresh();
		}
		const links = frm.dashboard.links_area;
		if (links?.body && !links.body.hasClass("hide")) {
			const key = "form-links-closed";
			const previous = localStorage.getItem(key);
			links.collapse(true);
			if (previous === null) localStorage.removeItem(key);
			else localStorage.setItem(key, previous);
		}
		const roles = ["PR Director", "PR User", "PR Manager", "PR Administrator", "PR Officer", "System Manager"];
		if (frm.is_new() || !frappe.user.has_role(roles)) return;
		const simplified = frappe.user.has_role("PR User") && !frappe.user.has_role([
			"PR Director", "PR Administrator", "PR Manager", "System Manager", "Accounts Manager", "Finance Officer"
		]);
		const actions = simplified ? ["PR Donation Entry"] : ["PR Activity", "PR Interest", "Donation Entry"];
		for (const dt of actions) {
			if (frappe.model.can_create(dt)) {
				frm.add_custom_button(__(dt), () => frappe.new_doc(dt, {donor: frm.doc.name}), __("Create"));
			}
		}
		frm.add_custom_button(__("Donor 360"), () => show_pr_profile(frm.doc.name))
			.removeClass("btn-default").addClass("pr360-open")
			.prepend(pr360_icon("profile"))
			.attr("aria-haspopup", "dialog");
	}
});

function pr360_icon(key) {
	const paths = {
		profile: "M8 18c-4-1-6-3-6-6s2-5 5-6m10 0c3 1 5 3 5 6s-2 5-5 6l1-3m-1 3 3 1 M9 8a3 3 0 1 0 6 0 3 3 0 1 0-6 0 M7 16a5 4 0 0 1 10 0",
		activity: "M2 12h5l3-8 4 16 3-8h5",
		visit: "M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0 M9 10a3 3 0 1 0 6 0 3 3 0 1 0-6 0",
		call: "M4 3h4l2 5-3 2a17 17 0 0 0 7 7l2-3 5 2v4c-1 3-9 0-13-4S1 5 4 3Z",
		meeting: "M3 5h18v16H3z M3 10h18 M8 3v4m8-4v4 M9 15l2 2 4-4",
		interest: "M12 21 3 12C-1 5 7 1 12 7c5-6 13-2 9 5Z",
		history: "M3 4v6h6 M3 10a9 9 0 1 1 1 7 M12 7v5l3 2"
	};
	return $('<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="' + paths[key] + '"/></svg>');
}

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
	const root = dialog.fields_dict.profile.$wrapper.addClass("pr360");
	const date = value => value ? frappe.datetime.str_to_user(value) : "—";
	const tag = (parent, css, text) => $("<div>").addClass(css).text(text).appendTo(parent);
	const head = $("<div class='identity'>").appendTo(root);
	const name = p.custom_english_name || p.donor_name || p.name;
	const initials = name.trim().split(/\s+/).slice(0, 2).map(word => word[0]).join("").toUpperCase();
	const portrait = tag(head, "portrait", initials).attr("aria-hidden", "true");
	if (p.image && /^\/(private\/)?files\//.test(p.image)) {
		$("<img alt=''>").one("error", function () { $(this).remove(); }).attr("src", p.image).appendTo(portrait);
	}
	const identity = $("<div class='who'>").appendTo(head);
	tag(identity, "name", name).attr("dir", "auto");
	const subtitle = [p.custom_arabic_name !== name && p.custom_arabic_name, __(p.donor_type || ""), p.professional_title, p.custom_city];
	tag(identity, "subtitle", subtitle.filter(Boolean).join(" · "));
	if (p.custom_relationship_status) {
		const color = {Active: "green", Good: "green", "At Risk": "orange", Prospect: "blue"}[p.custom_relationship_status] || "gray";
		tag(head, "indicator-pill " + color, __(p.custom_relationship_status));
	}
	const nav = $("<div class='nav nav-tabs' role='tablist'>").appendTo(root);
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
	function group(parent, title, entries, css = "") {
		const populated = entries.filter(([, v]) => v != null && v !== "");
		if (!populated.length) return;
		const block = $("<div class='details'>").addClass(css).appendTo(parent);
		tag(block, "heading", title);
		const row = $("<div class='facts'>").appendTo(block);
		for (const [label, value] of populated) {
			const cell = $("<div>").appendTo(row);
			tag(cell, "caption", label);
			tag(cell, "value", value).attr("dir", "auto");
		}
	}
	const overview = panel("overview");
	const metrics = $("<div class='metrics'>").appendTo(overview);
	for (const [icon, label, count] of [
		["activity", __("Activities"), s.activity_count], ["visit", __("Visits"), s.visits],
		["call", __("Calls"), s.calls], ["meeting", __("Meetings"), s.meetings],
		["interest", __("Interests"), s.interest_count]
	]) {
		const cell = $("<div class='metric'>").appendTo(metrics);
		cell.append(pr360_icon(icon));
		tag(cell, "caption", label);
		tag(cell, "value", count);
	}
	group(overview, __("Key dates"), [[__("First Relationship Date"), date(p.custom_first_relationship_date)],
		[__("Last Activity"), date(s.last_activity)], [__("Next Follow-up"), s.next_follow_up ? date(s.next_follow_up) : __("Not scheduled")]], "dates");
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
	if (!panel("contact").children().length) tag(panel("contact"), "empty", __("No contact details recorded."));
	if (s.donations_by_currency) {
		const giving = panel("giving");
		group(giving, __("Submitted donations"), [[__("Donation Count"), s.donation_count],
			[__("Projects Supported"), s.projects_supported], [__("Last Donation Date"), date(s.last_donation_date)]]);
		group(giving, __("Totals by currency"), s.donations_by_currency.map(r => [r.currency, format_currency(r.donation_amount, r.currency)]));
		if (!s.donation_count) tag(giving, "empty", __("No submitted donations."));
	}
	function renderTimeline(data) {
		const body = panel("timeline").empty();
		if (!data.timeline.length) tag(body, "empty", __("No history recorded."));
		for (const event of data.timeline) {
			const link = $("<a class='event'>").appendTo(body);
			link.attr("href", frappe.utils.get_form_link(event.doctype, event.name));
			link.append(pr360_icon("history"));
			const info = $("<div>").appendTo(link);
			tag(info, "caption", [date(event.date.slice(0, 10)), __(event.doctype)].join(" · "));
			tag(info, "value", event.title || event.name);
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
