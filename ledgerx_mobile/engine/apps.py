"""Rules for the Mobile Apps page (pure python, no frappe): download links, the server address the phone apps
must be given, warnings about it, and the QR images."""
import io
import ipaddress
import re
from urllib.parse import urlsplit

DEFAULT_BASE = "https://github.com/tarekahmedabdelsabour-dev/ledgerx_mobile/releases/latest/download/"
MAX_QR_TEXT = 500
MAX_ORIGIN = 300

APK_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*\.apk$")

# What the page shows until the owner edits the table in Mobile Apps Settings (key = flavor in flavors.json).
DEFAULT_APPS = [
	{"app_key": "customer", "title": "Laundry Customer", "audience": "Customers who send their clothes and carpets to the laundry: they place and follow orders.",
	 "apk_file": "LedgerX-Laundry-Customer.apk", "app_path": "/laundry", "role_hint": "Any customer account"},
	{"app_key": "driver", "title": "Laundry Driver", "audience": "Drivers who collect and deliver laundry orders and confirm each handover with its code.",
	 "apk_file": "LedgerX-Laundry-Driver.apk", "app_path": "/laundry-staff", "role_hint": "Laundry Driver"},
	{"app_key": "employee", "title": "Employee Portal", "audience": "Employees: leave balance, requests, advances, attendance and penalties.",
	 "apk_file": "LedgerX-Employee.apk", "app_path": "/my-hr", "role_hint": "Employee"},
	{"app_key": "salesman", "title": "Salesman", "audience": "Sales representatives in the field: customers, orders and collections.",
	 "apk_file": "LedgerX-Salesman.apk", "app_path": "/salesman", "role_hint": "Sales User"},
	{"app_key": "fleet", "title": "Fleet Driver", "audience": "Fleet drivers: trips, fuel and vehicle follow-up.",
	 "apk_file": "LedgerX-Fleet-Driver.apk", "app_path": "/driver", "role_hint": "Fleet Driver"},
	{"app_key": "scanner", "title": "Barcode Scanner", "audience": "Anyone who counts, receives or looks up stock: scan with the camera, works without internet.",
	 "apk_file": "LedgerX-Scanner.apk", "app_path": "/scanner", "role_hint": "Scanner User"},
	{"app_key": "restaurant", "title": "Restaurant Cashier", "audience": "Cashiers and waiters: open tables, take orders, send them to the kitchen and take payment.",
	 "apk_file": "LedgerX-Restaurant.apk", "app_path": "/restaurant-pos", "role_hint": "Restaurant Cashier"},
	{"app_key": "kitchen", "title": "Kitchen Screen", "audience": "The kitchen: the dishes waiting at each station, from new to served.",
	 "apk_file": "LedgerX-Kitchen.apk", "app_path": "/kitchen-display", "role_hint": "Restaurant Kitchen"},
]


class AppsError(ValueError):
	"""`code` is a key of ui_text.MESSAGES; callers translate it."""

	def __init__(self, code):
		super().__init__(code)
		self.code = code


def _split(value):
	"""A plain http(s) address with a host and no credentials, or None."""
	try:
		parts = urlsplit(str(value or "").strip())
		host = parts.hostname
		parts.port  # noqa: B018  (raises on a bad port)
	except ValueError:
		return None
	if parts.scheme not in ("http", "https") or not host or parts.username or parts.password or "@" in parts.netloc:
		return None
	return parts


def normalize_base(value):
	text = str(value or "").strip()
	if not text:
		return DEFAULT_BASE
	parts = _split(text)
	if parts is None or parts.query or parts.fragment or "?" in text or "#" in text:
		raise AppsError("bad_url")
	return text.rstrip("/") + "/"


def download_url(base, apk_file):
	name = str(apk_file or "")
	if not APK_NAME.match(name):
		raise AppsError("bad_file")
	return normalize_base(base) + name


def server_origin(value):
	"""scheme://host[:port], lower case, nothing else: the only thing the apps need to be told."""
	parts = _split(value)
	if parts is None:
		raise AppsError("bad_server")
	origin = f"{parts.scheme}://{parts.netloc.lower()}"
	if len(origin) > MAX_ORIGIN:
		raise AppsError("bad_server")
	return origin


def pick_server(owner_value, browser_value):
	"""The owner's address wins; otherwise the address this page was opened with; otherwise nothing."""
	for value in (owner_value, browser_value):
		if str(value or "").strip():
			return server_origin(value)
	return ""


def _is_private_host(host):
	if host == "localhost" or host.endswith((".localhost", ".local")):
		return True
	try:
		ip = ipaddress.ip_address(host)
	except ValueError:
		return False
	return ip.is_private or ip.is_loopback or ip.is_link_local


def server_notice(url):
	"""None when the address is fine, otherwise why a phone may not reach it or why it will not last."""
	if not str(url or "").strip():
		return "missing"
	parts = _split(url)
	if parts is None:
		return "missing"
	host = (parts.hostname or "").lower()
	if _is_private_host(host):
		return "local"
	if host.endswith(".trycloudflare.com"):
		return "temporary"
	if parts.scheme == "http":
		return "plain_http"
	return None


def qr_svg(text):
	"""An inline <svg> (it scales with its box) holding `text`; raises AppsError for empty or oversized text."""
	value = str(text or "")
	if not value or len(value) > MAX_QR_TEXT:
		raise AppsError("bad_qr_text")
	import segno

	qr = segno.make(value, error="m", micro=False)
	out = io.BytesIO()
	qr.save(out, kind="svg", scale=1, border=2, dark="#0f172a", light="#ffffff", xmldecl=False, svgns=True, nl=False, omitsize=True)
	return out.getvalue().decode("utf-8")


def build_cards(rows, base):
	"""One dict per app that is switched on and has a valid file name; a bad row is skipped, never fatal."""
	cards = []
	for row in rows:
		if not row.get("enabled"):
			continue
		try:
			url = download_url(base, row.get("apk_file"))
			qr = qr_svg(url)
		except AppsError:
			continue
		cards.append({
			"key": row.get("app_key") or "",
			"title": row.get("title") or "",
			"audience": row.get("audience") or "",
			"role_hint": row.get("role_hint") or "",
			"path": row.get("app_path") or "",
			"apk_file": row.get("apk_file"),
			"download_url": url,
			"qr": qr,
		})
	return cards
