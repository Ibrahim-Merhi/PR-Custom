frappe.ui.form.on("PR Donation Entry", {
	setup(frm) {
		frm.set_query("custom_branch", () => ({filters: {custom_company: frm.doc.company}}));
		frm.set_query("mode_of_payment", () => ({filters: {enabled: 1}}));
	},
	async onload(frm) {
		if (!frm.is_new()) return;
		if (!frm.doc.company) {
			await frm.set_value("company", frappe.defaults.get_user_default("Company"));
		}
		if (frm.doc.donor) await frm.trigger("donor");
	},
	async donor(frm) {
		if (!frm.is_new()) return;
		const donor = frm.doc.donor;
		await frm.set_value("custom_branch", null);
		if (!donor) return;
		const {message} = await frappe.db.get_value("Donor", donor, ["custom_center", "donor_name"]);
		if (frm.doc.donor !== donor || !message) return;
		await frm.set_value("donor_name", message.donor_name);
		if (message.custom_center && !frm.doc.custom_branch) {
			const branch = await frappe.db.get_link_options("Branch", message.custom_center,
				{custom_company: frm.doc.company});
			if (frm.doc.donor === donor && !frm.doc.custom_branch &&
				branch.some(row => row.value === message.custom_center)) {
				await frm.set_value("custom_branch", message.custom_center);
			}
		}
	},
	async company(frm) {
		await frm.set_value("custom_branch", null);
		await frm.trigger("mode_of_payment");
	},
	async mode_of_payment(frm) {
		const {company, mode_of_payment} = frm.doc;
		await frm.set_value("currency", null);
		if (!company || !mode_of_payment) return;
		const currency = await frappe.xcall(
			"custom_pr.custom_pr.doctype.pr_donation_entry.pr_donation_entry.payment_currency",
			{company, mode_of_payment}
		);
		if (frm.doc.company === company && frm.doc.mode_of_payment === mode_of_payment) {
			await frm.set_value("currency", currency);
			frm.refresh_field("donation_amount");
		}
	},
	refresh(frm) {
		if (frm.is_new()) {
			frm.set_intro(__("Check the receipt before saving. Finance will review it separately."), "blue");
			return;
		}
		frm.disable_save();
		if (!frappe.model.can_create("Donation Entry")) return;
		frm.add_custom_button(__("Review in Accounting"), async () => {
			const d = frm.doc;
			const {message} = await frappe.db.get_value("Donation Entry", {pr_source: d.name}, "name");
			if (message) return frappe.set_route("Form", "Donation Entry", message.name);
			frappe.new_doc("Donation Entry", {}, doc => {
				for (const key of ["donor", "donor_name", "posting_date", "reference_no", "company", "custom_branch", "remarks"]) {
					doc[key] = d[key];
				}
				doc.pr_source = d.name;
				const row = doc.payments?.[0] || frappe.model.add_child(doc, "Donation Payment Detail", "payments");
				for (const key of ["mode_of_payment", "donation_amount", "currency"]) row[key] = d[key];
			});
		}).addClass("btn-primary");
	}
});
