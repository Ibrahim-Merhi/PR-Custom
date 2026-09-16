import frappe

PRIVILEGED = {"PR Manager", "PR Administrator", "System Manager"}


def _can_view_sensitive(user=None):
	return bool(PRIVILEGED.intersection(frappe.get_roles(user)))


def activity_query(user=None):
	if _can_view_sensitive(user):
		return ""
	return "`tabPR Activity`.`clearance_level` in ('Public', 'Internal')"


def activity_permission(doc, user=None, permission_type=None):
	if permission_type not in (None, "read", "select", "report", "export", "print", "email"):
		return None
	return _can_view_sensitive(user) or doc.clearance_level in ("Public", "Internal")
