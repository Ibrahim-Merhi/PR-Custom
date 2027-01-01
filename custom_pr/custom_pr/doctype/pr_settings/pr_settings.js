frappe.ui.form.on("PR Settings", {
	setup(frm) {
		frm.set_query("donor", "anonymous_accounts", (doc, cdt, cdn) => ({
			filters: {custom_state: locals[cdt][cdn].state, custom_pr_collection: locals[cdt][cdn].donation_type}
		}));
	}
});

frappe.ui.form.on("PR Settings", {
	refresh(frm) {
		if (!frappe.user_roles.includes("Accounts Manager") || !frappe.model.can_create("Donor")) return;
		frm.add_custom_button(__("Create shared donor"), () => {
			if (frm.is_dirty()) return frappe.msgprint(__("Save PR Settings first."));
			const dialog = new frappe.ui.Dialog({
				title: __("Create shared donor"),
				fields: [
					{fieldname:"company", label:__("Company"), fieldtype:"Link", options:"Company", reqd:1,
						onchange: () => dialog.set_value("account", null)},
					{fieldname:"state", label:__("State"), fieldtype:"Link", options:"State", reqd:1},
					{fieldname:"donation_type", label:__("Donation Type"), fieldtype:"Select",
						options:["فاعل خير","فاعلة خير"], reqd:1},
					{fieldname:"account", label:__("Default Account"), fieldtype:"Link", options:"Account", reqd:1,
						get_query: () => ({filters:{company:dialog.get_value("company"), is_group:0, disabled:0}})}
				],
				primary_action_label: __("Create and link"),
				async primary_action(values) {
					await frappe.call({method:"custom_pr.anonymous.create_shared_donor", args:values, freeze:true});
					dialog.hide();
					await frm.reload_doc();
				}
			});
			dialog.show();
		});
	}
});
