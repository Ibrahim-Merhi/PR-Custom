frappe.ui.form.on("Donor", {
	refresh(frm) {
		if (frm.is_new()) return;
		const add = (label, doctype) => frm.add_custom_button(__(label), () => {
			frappe.new_doc(doctype, { donor: frm.doc.name, identifier: frm.doc.custom_identifier, collector: frm.doc.custom_collector });
		}, __("Create"));
		add("PR Activity", "PR Activity");
		add("PR Interest", "PR Interest");
		frm.add_custom_button(__("Donation Entry"), () => frappe.new_doc("Donation Entry", {
			donor: frm.doc.name, pr_identifier: frm.doc.custom_identifier, pr_collector: frm.doc.custom_collector
		}), __("Create"));
	}
});
