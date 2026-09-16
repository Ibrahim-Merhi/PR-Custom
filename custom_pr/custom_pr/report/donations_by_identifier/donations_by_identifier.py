from custom_pr.reporting import donation_snapshot_report


def execute(filters=None):
	return donation_snapshot_report(filters, "pr_identifier")
