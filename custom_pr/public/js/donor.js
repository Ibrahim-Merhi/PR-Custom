frappe.ui.form.on("Donor", {
	setup(frm) {
		for (const key of ["custom_identifier", "custom_collector"]) {
			frm.set_query(key, () => ({filters: {status: "Active"}}));
		}
	},
	refresh(frm) {
		if (frm.is_new() || !frappe.user.has_role(["PR Director", "PR User", "PR Manager", "PR Administrator", "PR Officer", "System Manager"])) return;
		for (const dt of ["PR Activity", "PR Interest", "Donation Entry"]) {
			if (!frappe.model.can_create(dt)) continue;
			frm.add_custom_button(__(dt), () => frappe.new_doc(dt, {donor: frm.doc.name}), __("Create"));
		}
		frm.add_custom_button(__("Donor 360"), async () => {
			const donor = frm.doc.name;
			const dialog = new frappe.ui.Dialog({title: __("Donor 360"), size: "large",
				fields: [{fieldname: "profile", fieldtype: "HTML"}]});
			const body = dialog.fields_dict.profile.$wrapper;
			async function load(offset) {
				const data = await frappe.xcall("custom_pr.api.donor.get_donor_360", {donor, offset});
				body.empty();
				$("<h4>").text(data.profile.donor_name).appendTo(body);
				const grid = $("<div class='row'>").appendTo(body);
				function card(label, value) {
					if (value == null || value === "") return;
					const cell = $("<div class='col-6 col-md-4 mb-3'>").appendTo(grid);
					$("<div class='text-muted small'>").text(__(label)).appendTo(cell);
					$("<strong>").text(value).appendTo(cell);
				}
				for (const [key, value] of Object.entries({...data.profile, ...data.summary})) {
					if (["name", "image", "donor_name", "donations_by_currency"].includes(key)) continue;
					card(frappe.unscrub(key.replace(/^custom_/, "")), value);
				}
				for (const total of data.summary.donations_by_currency || []) {
					card(total.currency, format_currency(total.donation_amount, total.currency));
				}
				$("<h5>").text(__("Timeline")).appendTo(body);
				for (const e of data.timeline) {
					const link = $("<a class='d-block py-2 border-top'>").appendTo(body);
					link.attr("href", frappe.utils.get_form_link(e.doctype, e.name));
					link.text([e.date.slice(0, 10), __(e.doctype), e.title].join(" · "));
				}
				const {limit, more} = data.pagination;
				for (const [label, target] of [["Previous", offset - limit], ["Next", offset + limit]]) {
					if (target < 0 || (target > offset && !more)) continue;
					$("<button class='btn btn-default btn-sm m-1'>").text(__(label)).click(() => load(target)).appendTo(body);
				}
			}
			await load(0);
			dialog.show();
		});
	}
});
