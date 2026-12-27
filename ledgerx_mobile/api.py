import frappe
from frappe import _

from ledgerx_mobile.engine import apps
from ledgerx_mobile.ui_text import INSTALL_STEPS, MESSAGES, NOTICES


def _require_desk_user():
	user = frappe.session.user
	if user == "Guest" or frappe.db.get_value("User", user, "user_type") != "System User":
		frappe.throw(_(MESSAGES["not_permitted"]), frappe.PermissionError)


def _fail(error):
	frappe.throw(_(MESSAGES[error.code]))


@frappe.whitelist(methods=["POST"])
def get_apps(server_url: str | None = None):
	"""Everything the Mobile Apps page draws: the server address with its QR and warning, and one card per app.

	`server_url` is the address the browser used to open the page; the owner's own address in the settings wins."""
	_require_desk_user()
	settings = frappe.get_single("Mobile Apps Settings")
	try:
		base = apps.normalize_base(settings.download_base)
		owner = str(settings.server_address or "").strip()
		if owner:
			server = apps.pick_server(owner, None)  # the owner's own typo is reported, not hidden
		else:
			try:
				server = apps.pick_server(None, server_url)
			except apps.AppsError:
				server = ""  # a bad address from the browser is just ignored
		cards = apps.build_cards([row.as_dict() for row in settings.apps], base)
		notice = apps.server_notice(server)
		return {
			"server": {
				"url": server,
				"qr": apps.qr_svg(server) if server else "",
				"notice": _(NOTICES[notice]) if notice else "",
				"notice_kind": notice or "",
			},
			"apps": cards,
			"steps": [_(step) for step in INSTALL_STEPS],
			"can_edit": bool(frappe.has_permission("Mobile Apps Settings", "write")),
		}
	except apps.AppsError as error:
		_fail(error)
