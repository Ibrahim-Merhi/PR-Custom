import json

import frappe
from frappe.desk import desktop

from custom_pr.permissions import regular_pr


def shortcuts():
	return [
		dict(label="Donors", type="DocType", link_to="Donor", doc_view="List", color="Blue"),
		dict(label="Donation Entry", type="DocType", link_to="PR Donation Entry", doc_view="List", color="Green"),
	]


@frappe.whitelist()
def sidebar():
	result = desktop.get_workspace_sidebar_items()
	if regular_pr():
		for page in result["pages"]:
			if page.name == "PR" and page.public:
				page.content = json.dumps([
					dict(id=f"pr-{i}", type="shortcut", data=dict(shortcut_name=item["label"], col=6))
					for i, item in enumerate(shortcuts())
				])
	return result


@frappe.whitelist()
def desktop_page(page):
	if frappe.parse_json(page).get("name") == "PR" and regular_pr():
		ws = desktop.Workspace(frappe.parse_json(page), minimal=True)
		if not ws.is_permitted():
			frappe.throw(frappe._("Access denied"), frappe.PermissionError)
		result = {key: {"items": []} for key in (
			"cards", "charts", "onboardings", "quick_lists", "number_cards", "custom_blocks"
		)}
		# Desk matches each translated block name against the returned widget label.
		items = shortcuts()
		for item in items:
			item["label"] = frappe._(item["label"])
		result["shortcuts"] = {"items": items}
		return result
	return desktop.get_desktop_page(page)
