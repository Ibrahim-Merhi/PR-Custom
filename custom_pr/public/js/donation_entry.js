frappe.ui.form.on("Donation Entry", {
	donor(frm) {
		if (!frm.doc.donor || (frm.doc.pr_identifier && frm.doc.pr_collector)) return;
		frappe.db.get_value("Donor", frm.doc.donor, ["custom_identifier", "custom_collector"]).then(({message}) => {
			if (!frm.doc.pr_identifier) frm.set_value("pr_identifier", message.custom_identifier);
			if (!frm.doc.pr_collector) frm.set_value("pr_collector", message.custom_collector);
		});
	}
});
