frappe.ui.form.on("PR Activity", {
	donor(frm) {
		if (!frm.doc.donor || (frm.doc.identifier && frm.doc.collector)) return;
		frappe.db.get_value("Donor", frm.doc.donor, ["custom_identifier", "custom_collector"]).then(({message}) => {
			if (!frm.doc.identifier) frm.set_value("identifier", message.custom_identifier);
			if (!frm.doc.collector) frm.set_value("collector", message.custom_collector);
		});
	}
});
