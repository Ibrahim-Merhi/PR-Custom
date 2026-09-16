from custom_pr.reporting import activity_summary


def execute(filters=None):
	return activity_summary(filters, "identifier")
