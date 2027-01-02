frappe.ui.form.on("Relief Order", {
	refresh(frm) {
		const state = frm.doc.workflow_state || (frm.is_new() ? "Draft" : null);
		const rules = {
			order_details: ["Relief User", "Draft"],
			recommendations: ["Relief Coordinator", "Waiting RC Approval", "In RC Review"],
			recommendations_am: ["Area Manager", "Waiting AM Approval", "In AM Review"],
			recommendations_dm: ["Department Manager", "Waiting DM Approval", "In DM Review"],
			final_management_result: ["CEO", "Waiting CEO Approval", "Waiting CEO Review"],
			order_details_for_orphan_sponsorship_call: ["Relief Coordinator", "Waiting RC Approval", "In RC Review"],
		};
		for (const [field, [role, ...states]] of Object.entries(rules)) {
			frm.toggle_enable(field, states.includes(state) && frappe.user_roles.includes(role));
		}
	},
});
