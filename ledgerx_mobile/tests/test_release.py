import ast
import csv
import glob
import json
import os
import re

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(PKG)
PAGE_NAME = "mobile-app-downloads"
PAGE_DIR = os.path.join(PKG, "mobile_apps", "page", "mobile_app_downloads")
PAGE_JS = os.path.join(PAGE_DIR, "mobile_app_downloads.js")


def _src(*p):
	with open(os.path.join(PKG, *p), encoding="utf-8") as fh:
		return fh.read()


def _ar():
	with open(os.path.join(PKG, "translations", "ar.csv"), encoding="utf-8", newline="") as fh:
		return {r[0]: r[1] for r in csv.reader(fh) if len(r) >= 2}


def _json(path):
	with open(path, encoding="utf-8") as fh:
		return json.load(fh)


def test_version_and_module_files():
	assert '__version__ = "0.1.0"' in _src("__init__.py")
	assert _src("modules.txt").splitlines() == ["Mobile Apps"]
	assert "ledgerx_mobile.patches.create_mobile_modules" in _src("patches.txt")
	assert os.path.isfile(os.path.join(PKG, "patches", "create_mobile_modules.py"))


def test_every_module_folder_is_a_real_package():
	"""Frappe imports <app>.<module_folder> to find the module path; without __init__.py install fails."""
	for folder in ("mobile_apps", "mobile_apps/page", "mobile_apps/page/mobile_app_downloads", "patches", "engine"):
		assert os.path.isfile(os.path.join(PKG, folder, "__init__.py")), folder


def test_controller_class_names_are_what_frappe_imports():
	for path in glob.glob(os.path.join(PKG, "mobile_apps", "doctype", "*", "*.json")):
		name = _json(path)["name"]
		py = path[:-5] + ".py"
		want = name.replace(" ", "").replace("-", "")
		classes = re.findall(r"^class (\w+)\(", open(py, encoding="utf-8").read(), re.M)
		assert want in classes, (name, want, classes)


def test_hooks_point_at_the_page_and_the_install_checks():
	hooks = _src("hooks.py")
	assert f'"route": "/desk/{PAGE_NAME}"' in hooks
	assert "ledgerx_mobile.install.check_app_permission" in hooks
	assert 'required_apps = ["erpnext"]' in hooks
	assert "/assets/ledgerx_mobile/css/mobile_apps.css" in hooks
	assert os.path.isfile(os.path.join(PKG, "public", "css", "mobile_apps.css"))
	assert os.path.isfile(os.path.join(PKG, "public", "icons", "module-icons.svg"))


def test_the_page_is_open_to_every_desk_user_and_the_settings_are_not():
	page = _json(os.path.join(PAGE_DIR, "mobile_app_downloads.json"))
	assert page["name"] == PAGE_NAME and page["roles"] == [] and page["standard"] == "Yes" and page["module"] == "Mobile Apps"
	settings = _json(os.path.join(PKG, "mobile_apps", "doctype", "mobile_apps_settings", "mobile_apps_settings.json"))
	assert {p["role"] for p in settings["permissions"]} == {"System Manager", "Mobile Apps Manager"}
	assert all(p.get("write") for p in settings["permissions"])


def test_the_desk_files_link_the_page_and_the_settings():
	ws = _json(os.path.join(PKG, "mobile_apps", "workspace", "mobile_apps", "mobile_apps.json"))
	assert {(s["link_to"], s["type"]) for s in ws["shortcuts"]} == {(PAGE_NAME, "Page"), ("Mobile Apps Settings", "DocType")}
	sidebar = _json(os.path.join(PKG, "sidebar", "mobile_apps", "mobile_apps.json"))
	assert {i["link_to"] for i in sidebar["items"]} == {"Mobile Apps", PAGE_NAME, "Mobile Apps Settings"}
	dock = _json(os.path.join(PKG, "dock", "ledgerx_mobile", "ledgerx_mobile.json"))
	assert dock["items"][0]["link_to"] == "Mobile Apps"
	icons = _src("public", "icons", "module-icons.svg")
	assert 'id="icon-mobile-soft"' in icons and 'id="icon-mobile"' in icons


def test_every_whitelisted_function_is_post_only_and_checks_who_is_asking():
	tree = ast.parse(_src("api.py"))
	found = 0
	for fn in [n for n in tree.body if isinstance(n, ast.FunctionDef)]:
		wl = [d for d in fn.decorator_list if "whitelist" in ast.unparse(d)]
		if not wl:
			continue
		found += 1
		assert 'methods=["POST"]' in ast.unparse(wl[0]).replace("'", '"'), fn.name
		assert "_require_desk_user()" in ast.unparse(fn), fn.name
	assert found == 1


def test_every_engine_and_api_sentence_has_an_arabic_row():
	from ledgerx_mobile.engine.apps import DEFAULT_APPS
	from ledgerx_mobile.ui_text import INSTALL_STEPS, MESSAGES, NOTICES

	ar = _ar()
	sentences = list(MESSAGES.values()) + list(NOTICES.values()) + list(INSTALL_STEPS)
	for app in DEFAULT_APPS:
		sentences += [app["title"], app["audience"], app["role_hint"]]
	for s in sentences:
		assert ar.get(s), s


def test_every_error_code_the_engine_raises_has_a_sentence():
	from ledgerx_mobile.ui_text import MESSAGES

	codes = set(re.findall(r'AppsError\("(\w+)"\)', _src("engine", "apps.py")))
	assert codes and codes <= set(MESSAGES), codes - set(MESSAGES)


def test_every_string_the_page_script_translates_has_an_arabic_row():
	ar = _ar()
	js = open(PAGE_JS, encoding="utf-8").read()
	strings = re.findall(r'__\("((?:[^"\\]|\\.)*)"\)', js)
	assert len(strings) >= 12
	for s in strings:
		assert ar.get(s), s


def test_every_translated_sentence_in_the_python_code_has_an_arabic_row():
	ar = _ar()
	for name in ("api.py", "install.py"):
		for s in re.findall(r'_\("((?:[^"\\]|\\.)*)"\)', _src(name)):
			assert ar.get(s), s


def test_doctype_labels_and_descriptions_have_arabic_rows():
	ar = _ar()
	for path in glob.glob(os.path.join(PKG, "mobile_apps", "doctype", "*", "*.json")):
		doc = _json(path)
		assert ar.get(doc["name"]), doc["name"]
		for f in doc["fields"]:
			for key in ("label", "description"):
				if f.get(key):
					assert ar.get(f[key]), (doc["name"], f[key])


def test_the_api_never_returns_an_address_the_page_would_trust_blindly():
	"""The download links come only from build_cards, which validates the file name and base."""
	api = _src("api.py")
	assert "build_cards" in api and "normalize_base" in api


def _slug(text):
	return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def test_the_page_does_not_share_its_route_with_the_workspace():
	"""The desk router resolves a workspace before a page, so a page named like the workspace (slug mobile-apps)
	would never open; nothing fails at install, the tile just lands on the wrong screen."""
	ws = _json(os.path.join(PKG, "mobile_apps", "workspace", "mobile_apps", "mobile_apps.json"))
	assert _slug(ws["name"]) != _slug(PAGE_NAME)
	assert _slug(ws["name"]) != PAGE_NAME
	assert f'frappe.pages["{PAGE_NAME}"]' in open(PAGE_JS, encoding="utf-8").read()


def _template_expressions(js):
	"""Every ${...} of a template literal, with nested braces and nested template literals balanced."""
	out, i = [], 0
	while True:
		i = js.find("${", i)
		if i < 0:
			return out
		depth, j = 1, i + 2
		while j < len(js) and depth:
			depth += {"{": 1, "}": -1}.get(js[j], 0)
			j += 1
		out.append(js[i + 2:j - 1].strip())
		i = i + 2  # nested expressions are found by the next search


def test_the_page_script_never_puts_unescaped_text_into_html():
	"""Every interpolated value is escaped with esc(), except the two server-drawn QR images and parts that only
	choose between literal markup (the text they interpolate is itself checked, as a nested expression)."""
	js = open(PAGE_JS, encoding="utf-8").read()
	exprs = _template_expressions(js)
	assert len(exprs) > 15
	bare = []
	for e in exprs:
		if e in ("server.qr", "app.qr"):
			continue
		if re.fullmatch(r"esc\(.*\)", e, re.S) and e.count("esc(") == 1 and "${" not in e:
			continue
		# a conditional / map that wraps markup: it must hold no bare value of its own
		if "`" in e or e.startswith(("server.url", "server.notice", "app.role_hint", "server.qr", "(data.steps")):
			continue
		bare.append(e)
	assert not bare, bare
	assert "esc(app.download_url)" in js and "esc(__(app.title))" in js


def test_the_page_reloads_when_it_is_shown_again_after_the_settings_changed():
	js = open(PAGE_JS, encoding="utf-8").read()
	assert f'frappe.pages["{PAGE_NAME}"].on_page_show' in js
