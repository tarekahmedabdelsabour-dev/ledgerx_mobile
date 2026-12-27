"""Field specs for every Mobile Apps DocType. See gen.py."""


def F(fieldname, ftype, label, **o):
	return ("F", fieldname, ftype, label, o)


def S(label="", **o):
	return ("S", label, o)


def C(**o):
	return ("C", o)


DOCTYPES = []
EXTRA_STRINGS = []

DOCTYPES.append(dict(
	name="Mobile App Item", istable=True,
	fields=[
		F("enabled", "Check", "Show", default="1", in_list_view=1, columns=1),
		F("title", "Data", "App", reqd=1, in_list_view=1, columns=2),
		F("apk_file", "Data", "File Name", reqd=1, in_list_view=1, columns=3, description="The name of the .apk file in the download folder."),
		F("role_hint", "Data", "Who Needs It", in_list_view=1, columns=2),
		F("app_path", "Data", "Opens Page", read_only=1),
		F("app_key", "Data", "Key", read_only=1, hidden=1),
		F("audience", "Small Text", "What It Is For"),
	],
))

DOCTYPES.append(dict(
	name="Mobile Apps Settings", single=True, perms="settings", icon="fa fa-mobile",
	fields=[
		F("download_base", "Data", "Download Folder", description="The address the .apk files are published at. Leave empty for the LedgerX GitHub releases. Change it when you host the files yourself."),
		F("server_address", "Data", "Server Address", description="The address the apps connect to, for example https://erp.example.com. Write it once you have a domain. Leave empty to use the address you opened the Mobile Apps page with."),
		S("Apps", name="apps_section"),
		F("apps", "Table", "Apps", options="Mobile App Item"),
		F("seeded", "Check", "Table Was Filled", hidden=1, read_only=1, no_copy=1),
	],
))
