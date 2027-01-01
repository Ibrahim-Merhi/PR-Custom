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
	if frappe.has_permission("PR Donation Entry", "create"):
		for page in result["pages"]:
			if page.public and extra_shortcut(page.name):
				blocks = json.loads(page.content or "[]")
				if not any(b.get("id") == "pr-receipts" for b in blocks):
					blocks.insert(0, dict(id="pr-receipts", type="shortcut",
						data=dict(shortcut_name="Donation Entry", col=3)))
					page.content = json.dumps(blocks)
	return result


def extra_shortcut(name):
	return name == "Relief Management" or (name == "PR" and not regular_pr())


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
	result = desktop.get_desktop_page(page)
	if result and extra_shortcut(frappe.parse_json(page).get("name")) and frappe.has_permission("PR Donation Entry", "create"):
		item = shortcuts()[1]
		item["label"] = frappe._(item["label"])
		result["shortcuts"]["items"].insert(0, item)
	return result
