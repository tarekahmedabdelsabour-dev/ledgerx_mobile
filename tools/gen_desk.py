"""Writes the workspace, sidebar, dock, page and icon files for the Mobile Apps tile (the workspace is /desk/mobile-apps, the page is /desk/mobile-app-downloads).
Run from the repo root: python3 tools/gen_desk.py"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "ledgerx_mobile")
STAMP = "2026-12-27 07:00:00.000000"
APP, MODULE, TITLE = "ledgerx_mobile", "Mobile Apps", "Mobile Apps"
DIR = "mobile_apps"
PAGE = "mobile-app-downloads"  # NOT "mobile-apps": the workspace owns that slug and the router opens workspaces first

# (label, link_to, link_type, sidebar icon)
ITEMS = [
	("Mobile Apps", PAGE, "Page", "mobile"),
	("Mobile Apps Settings", "Mobile Apps Settings", "DocType", "settings"),
]


def dump(path, data):
	os.makedirs(os.path.dirname(path), exist_ok=True)
	with open(path, "w", encoding="utf-8") as fh:
		json.dump(data, fh, indent=1, ensure_ascii=False)
		fh.write("\n")


def stub(path, text=""):
	if not os.path.exists(path):
		os.makedirs(os.path.dirname(path), exist_ok=True)
		with open(path, "w", encoding="utf-8") as fh:
			fh.write(text)


shortcuts = []
for label, link, kind, _icon in ITEMS:
	s = {"label": label, "link_to": link, "type": kind}
	if kind == "DocType":
		s["doc_view"] = "List"
	shortcuts.append(s)

content = [{"id": "mobile_header", "type": "header", "data": {"text": '<span class="h4"><b>Mobile Apps</b></span>', "col": 12}}]
for i, (label, *_rest) in enumerate(ITEMS):
	content.append({"id": f"mobile_sc_{i}", "type": "shortcut", "data": {"shortcut_name": label, "col": 3}})

dump(os.path.join(PKG, DIR, "workspace", "mobile_apps", "mobile_apps.json"), {
	"charts": [], "content": json.dumps(content), "creation": STAMP, "custom_blocks": [], "docstatus": 0, "doctype": "Workspace",
	"for_user": "", "hide_custom": 1, "icon": "mobile", "idx": 1, "is_hidden": 0, "label": TITLE, "title": TITLE, "type": "Workspace",
	"standard": 1, "links": [], "modified": STAMP, "modified_by": "Administrator", "module": MODULE, "name": TITLE,
	"number_cards": [], "owner": "Administrator", "parent_page": "", "public": 1, "quick_lists": [], "roles": [], "sequence_id": 41.0,
	"shortcuts": shortcuts,
})

items = [{"child": 0, "collapsible": 1, "doctype": "Sidebar Item", "icon": "house", "idx": 1, "indent": 0, "keep_closed": 0,
          "label": "Home", "link_to": TITLE, "link_type": "Workspace", "parentfield": "items", "parenttype": "Sidebar",
          "show_arrow": 0, "type": "Link"}]
for n, (label, link, kind, icon) in enumerate(ITEMS, start=2):
	items.append({"child": 0, "collapsible": 1, "doctype": "Sidebar Item", "icon": icon, "idx": n, "indent": 0, "keep_closed": 0,
	              "label": label, "link_to": link, "link_type": kind, "parentfield": "items", "parenttype": "Sidebar",
	              "show_arrow": 0, "type": "Link"})
dump(os.path.join(PKG, "sidebar", "mobile_apps", "mobile_apps.json"), {
	"app": APP, "doctype": "Sidebar", "header_icon": "mobile", "items": items, "module": MODULE, "name": TITLE,
	"standard": 1, "title": TITLE,
})

dump(os.path.join(PKG, "dock", APP, APP + ".json"), {
	"app": APP, "creation": STAMP, "docstatus": 0, "doctype": "Dock", "idx": 0,
	"items": [{"added": 0, "hidden": 0, "icon": "mobile-soft", "link_to": TITLE, "link_type": "Sidebar", "title": TITLE}],
	"modified": STAMP, "modified_by": "Administrator", "name": APP, "owner": "Administrator", "standard": 1,
})

# The page itself: open to every desk user (no roles); who may EDIT the settings is decided on that DocType.
page_dir = os.path.join(PKG, DIR, "page", PAGE.replace("-", "_"))
stub(os.path.join(PKG, DIR, "page", "__init__.py"))
stub(os.path.join(page_dir, "__init__.py"))
stub(os.path.join(page_dir, PAGE.replace("-", "_") + ".py"))
dump(os.path.join(page_dir, PAGE.replace("-", "_") + ".json"), {
	"content": None, "creation": STAMP, "docstatus": 0, "doctype": "Page", "idx": 0, "modified": STAMP, "modified_by": "Administrator",
	"module": MODULE, "name": PAGE, "owner": "Administrator", "page_name": PAGE, "roles": [], "standard": "Yes", "system_page": 0, "title": TITLE,
})

os.makedirs(os.path.join(PKG, "public", "icons"), exist_ok=True)
with open(os.path.join(PKG, "public", "icons", "module-icons.svg"), "w", encoding="utf-8") as fh:
	fh.write('''<?xml version="1.0" encoding="UTF-8"?>
<svg id="ledgerx-mobile-symbols" aria-hidden="true" style="display: none;" class="icon" xmlns="http://www.w3.org/2000/svg">
	<style>.lx-l{fill:var(--duotone-light,#cbd5e1);stroke:none}.lx-d{fill:none;stroke:var(--duotone-dark,#475569);stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}</style>
	<symbol id="icon-mobile-soft" viewBox="0 0 24 24"><rect x="2" y="3" width="20" height="18" rx="5" class="lx-l"/><rect x="8" y="5.5" width="8" height="13" rx="2" class="lx-d"/><path d="M11 16.5h2" class="lx-d"/></symbol>
	<symbol id="icon-mobile" viewBox="0 0 24 24"><rect x="7" y="2.5" width="10" height="19" rx="2.5" class="lx-d"/><path d="M10.5 18.5h3" class="lx-d"/></symbol>
</svg>
''')
print("desk files written")
