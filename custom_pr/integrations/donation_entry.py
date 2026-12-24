from custom_pr.api.common import default_representatives


def apply_representative_defaults(doc, method=None):
	default_representatives(doc, "pr_")
