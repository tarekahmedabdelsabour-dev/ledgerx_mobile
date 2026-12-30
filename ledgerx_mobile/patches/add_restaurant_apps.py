from ledgerx_mobile.install import add_missing_default_app


def execute():
	"""Sites filled before the restaurant apps existed get the cashier and the kitchen added to their list (once)."""
	add_missing_default_app("restaurant")
	add_missing_default_app("kitchen")
