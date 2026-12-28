import frappe

MODULE = "Mobile Apps"
ROLES = ("Mobile Apps Manager",)


def check_app_permission():
	"""The tile is for people who work in the desk; the apps themselves need no desk access."""
	if frappe.session.user == "Administrator":
		return True
	return frappe.db.get_value("User", frappe.session.user, "user_type") == "System User"


def ensure_modules():
	if not frappe.db.exists("Module Def", MODULE):
		frappe.get_doc({"doctype": "Module Def", "module_name": MODULE, "app_name": "ledgerx_mobile"}).insert(ignore_permissions=True)


def ensure_roles():
	for role in ROLES:
		if not frappe.db.exists("Role", role):
			frappe.get_doc({"doctype": "Role", "role_name": role, "desk_access": 1}).insert(ignore_permissions=True)


def ensure_default_apps():
	"""Fills the table once and never again: after that it is the owner's list, even if they empty it on purpose."""
	from ledgerx_mobile.engine.apps import DEFAULT_APPS

	if frappe.db.get_single_value("Mobile Apps Settings", "seeded"):
		return
	doc = frappe.get_single("Mobile Apps Settings")
	if not doc.apps:
		for row in DEFAULT_APPS:
			doc.append("apps", dict(row, enabled=1))
	doc.seeded = 1
	doc.flags.ignore_permissions = True
	doc.save()


def add_missing_default_app(app_key):
	"""For a site filled before an app existed: adds that one default app to the owner's list, once.
	Never touches the other rows, and does nothing when the row is already there."""
	from ledgerx_mobile.engine.apps import DEFAULT_APPS

	row = next((a for a in DEFAULT_APPS if a["app_key"] == app_key), None)
	if row is None or not frappe.db.get_single_value("Mobile Apps Settings", "seeded"):
		return
	doc = frappe.get_single("Mobile Apps Settings")
	if any(getattr(r, "app_key", None) == app_key or (isinstance(r, dict) and r.get("app_key") == app_key) for r in doc.apps):
		return
	doc.append("apps", dict(row, enabled=1))
	doc.flags.ignore_permissions = True
	doc.save()


def _run(fn):
	"""One failing step must never abort install/migrate: log it and continue."""
	try:
		fn()
		frappe.db.commit()
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title=f"ledgerx_mobile install step failed: {getattr(fn, '__name__', fn)}")


STEPS = [ensure_modules, ensure_roles, ensure_default_apps]


def after_install():
	for s in STEPS:
		_run(s)


def after_migrate():
	for s in STEPS:
		_run(s)
