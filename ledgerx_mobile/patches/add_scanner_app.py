from ledgerx_mobile.install import add_missing_default_app


def execute():
	"""Sites filled before the scanner app existed get it added to their list (once)."""
	add_missing_default_app("scanner")
