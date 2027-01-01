frappe.ui.form.on("PR Donation Entry", {
	setup(frm) {
		frm.set_query("donor", () => ({filters: {custom_pr_collection: ["is", "not set"]}}));
		for (const key of ["mandoub", "reference_name"]) {
			frm.set_query(key, () => ({filters: {status: "Active"}}));
		}
		frm.set_query("custom_branch", () => ({filters: {custom_company: frm.doc.company}}));
		frm.set_query("mode_of_payment", () => ({filters: {enabled: 1}}));
	},
	async donation_type(frm) {
		if (!frm.is_new()) return;
		const named = frm.doc.donation_type === "Named Donor";
		if (named) {
			await frm.set_value({mandoub: null, reference_name: null, reference_phone: null,
				state: null, alias_name: null, show_alias: 0, donor_name: null});
		} else {
			if (frm.doc.donor) await frm.set_value("donor", null);
			await frm.trigger("receipt_preview");
		}
	},
	receipt_preview(frm) {
		const d = frm.doc;
		if (!frm.is_new() || !d.donation_type || d.donation_type === "Named Donor") return;
		const suffix = d.show_alias && d.alias_name?.trim() ? " (" + d.alias_name.trim() + ")" : "";
		return frm.set_value("donor_name", d.donation_type + suffix);
	},
	alias_name(frm) { return frm.trigger("receipt_preview"); },
	show_alias(frm) { return frm.trigger("receipt_preview"); },
	async mandoub(frm) {
		const rep = frm.doc.mandoub;
		if (!frm.is_new()) return;
		if (!rep) return frm.set_value("state", null);
		const {message} = await frappe.db.get_value("PR Representative", rep, "state");
		if (frm.doc.mandoub === rep) await frm.set_value("state", message?.state || null);
	},
	async reference_name(frm) {
		const rep = frm.doc.reference_name;
		if (!frm.is_new()) return;
		await frm.set_value("reference_phone", null);
		if (!rep) return;
		const {message} = await frappe.db.get_value("PR Representative", rep, "phone_number");
		if (frm.doc.reference_name === rep) await frm.set_value("reference_phone", message?.phone_number);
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
				if (d.donation_type && d.donation_type !== "Named Donor") {
					doc.pr_collector = d.mandoub;
					doc.pr_identifier = d.reference_name;
					doc.is_anonymous_male = Number(d.donation_type === "فاعل خير");
					doc.is_anonymous_female = Number(d.donation_type === "فاعلة خير");
					doc.donor_name = d.donation_type;
				}
				const row = doc.payments?.[0] || frappe.model.add_child(doc, "Donation Payment Detail", "payments");
				for (const key of ["mode_of_payment", "donation_amount", "currency"]) row[key] = d[key];
			});
		}).addClass("btn-primary");
	}
});
