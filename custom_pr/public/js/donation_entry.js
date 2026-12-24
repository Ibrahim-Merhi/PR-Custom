frappe.ui.form.on("Donation Entry", {
	setup(frm) {
		for (const field of ["pr_identifier", "pr_collector"]) {
			frm.set_query(field, () => ({filters: {status: "Active"}}));
		}
	},
	async donor(frm) {
		if (!frm.is_new()) return;
		const donor = frm.doc.donor;
		const fields = ["pr_identifier", "pr_collector"];
		if (frm._pr_donor && frm._pr_donor !== donor) {
			await frm.set_value({pr_identifier: null, pr_collector: null});
		}
		frm._pr_donor = donor;
		if (!donor) return;
		const {message} = await frappe.db.get_value("Donor", donor, ["custom_identifier", "custom_collector"]);
		if (!message || frm.doc.donor !== donor || !frm.is_new()) return;
		for (const field of fields) {
			if (!frm.doc[field]) frm.set_value(field, message["custom_" + field.replace(/^pr_/, "")]);
		}
	}
});
