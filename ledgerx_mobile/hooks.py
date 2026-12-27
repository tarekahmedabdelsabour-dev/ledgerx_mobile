from ledgerx_mobile import __version__ as app_version  # noqa: F401

app_name = "ledgerx_mobile"
app_title = "LedgerX Mobile"
app_publisher = "LedgerX"
app_description = "The Android apps for customers, drivers, employees and salesmen, and a page to download them or scan their QR codes"
app_email = "hello@ledgerx.local"
app_license = "mit"

required_apps = ["erpnext"]

add_to_apps_screen = [
	{
		"name": "ledgerx_mobile",
		"logo": "/assets/ledgerx/images/apps/mobile.svg",
		"title": "Mobile Apps",
		"route": "/desk/mobile-app-downloads",
		"has_permission": "ledgerx_mobile.install.check_app_permission",
	}
]

after_install = "ledgerx_mobile.install.after_install"
after_migrate = "ledgerx_mobile.install.after_migrate"

app_include_icons = ["/assets/ledgerx_mobile/icons/module-icons.svg"]
app_include_css = ["/assets/ledgerx_mobile/css/mobile_apps.css"]
