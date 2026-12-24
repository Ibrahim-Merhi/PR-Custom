from custom_pr.reporting import execute_view


def execute(filters=None):
	return execute_view("performance", "performance", filters)
