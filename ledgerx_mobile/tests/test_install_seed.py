import types

import pytest

from ledgerx_mobile.engine.apps import DEFAULT_APPS


@pytest.fixture
def seeded(stub):
	state = {"seeded": 0, "rows": [], "saved": 0}
	stub.db = types.SimpleNamespace(get_value=lambda *a: None, get_single_value=lambda dt, f: state["seeded"], commit=lambda: None, rollback=lambda: None)

	class Doc:
		apps = state["rows"]
		flags = types.SimpleNamespace()

		def __init__(self):
			self.seeded = state["seeded"]          # a saved single comes back with what was saved

		def append(self, field, row):
			state["rows"].append(row)

		def save(self):
			state["saved"] += 1
			state["seeded"] = self.seeded

	stub.get_single = lambda dt: Doc()
	stub.state = state
	return stub


def test_the_table_gets_the_default_apps_once(seeded):
	install = seeded.load("install")
	install.ensure_default_apps()
	assert [r["app_key"] for r in seeded.state["rows"]] == [a["app_key"] for a in DEFAULT_APPS]
	assert all(r["enabled"] == 1 and r["apk_file"].endswith(".apk") for r in seeded.state["rows"])
	install.ensure_default_apps()  # the owner's list from now on, even if emptied on purpose
	assert seeded.state["saved"] == 1


def test_the_apps_tile_is_for_desk_users_only(stub):
	install = stub.load("install")
	stub.session.user = "web@b.c"
	assert install.check_app_permission() is False
	stub.session.user = "a@b.c"
	assert install.check_app_permission() is True
	stub.session.user = "Administrator"
	assert install.check_app_permission() is True


def test_a_table_that_already_has_rows_is_kept_and_marked_as_filled(seeded):
	seeded.state["rows"].append({"app_key": "mine", "enabled": 1})
	seeded.load("install").ensure_default_apps()
	assert [r["app_key"] for r in seeded.state["rows"]] == ["mine"] and seeded.state["seeded"] == 1


def test_a_site_filled_before_the_scanner_existed_gets_it_added_once_and_nothing_else_changes(seeded):
	seeded.state["seeded"] = 1
	seeded.state["rows"].extend([{"app_key": "customer", "enabled": 1}, {"app_key": "mine", "enabled": 0}])
	install = seeded.load("install")
	install.add_missing_default_app("scanner")
	keys = [r["app_key"] for r in seeded.state["rows"]]
	assert keys == ["customer", "mine", "scanner"]
	added = seeded.state["rows"][-1]
	assert added["enabled"] == 1 and added["apk_file"] == "LedgerX-Scanner.apk" and added["app_path"] == "/scanner"
	install.add_missing_default_app("scanner")                       # idempotent
	assert [r["app_key"] for r in seeded.state["rows"]].count("scanner") == 1


def test_an_app_key_that_is_not_a_default_is_ignored(seeded):
	seeded.state["seeded"] = 1
	seeded.load("install").add_missing_default_app("nope")
	assert seeded.state["rows"] == []


def test_the_scanner_default_has_arabic_for_every_string(seeded):
	row = next(a for a in DEFAULT_APPS if a["app_key"] == "scanner")
	import csv, os
	path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "translations", "ar.csv")
	arabic = {r[0] for r in csv.reader(open(path, encoding="utf-8", newline="")) if len(r) >= 2 and r[1].strip()}
	for field in ("title", "audience", "role_hint"):
		assert row[field] in arabic, row[field]


def test_a_site_filled_before_the_restaurant_apps_existed_gets_both_once(seeded):
	seeded.state["seeded"] = 1
	seeded.state["rows"].extend([{"app_key": "customer", "enabled": 1}, {"app_key": "mine", "enabled": 0}])
	install = seeded.load("install")
	for key in ("restaurant", "kitchen", "restaurant", "kitchen"):         # twice: idempotent
		install.add_missing_default_app(key)
	keys = [r["app_key"] for r in seeded.state["rows"]]
	assert keys == ["customer", "mine", "restaurant", "kitchen"]
	rows = {r["app_key"]: r for r in seeded.state["rows"]}
	assert rows["restaurant"]["apk_file"] == "LedgerX-Restaurant.apk" and rows["restaurant"]["app_path"] == "/restaurant-pos"
	assert rows["kitchen"]["apk_file"] == "LedgerX-Kitchen.apk" and rows["kitchen"]["app_path"] == "/kitchen-display"


def test_the_restaurant_defaults_have_arabic_for_every_string():
	import csv, os
	path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "translations", "ar.csv")
	arabic = {r[0] for r in csv.reader(open(path, encoding="utf-8", newline="")) if len(r) >= 2 and r[1].strip()}
	for key in ("restaurant", "kitchen"):
		row = next(a for a in DEFAULT_APPS if a["app_key"] == key)
		for field in ("title", "audience", "role_hint"):
			assert row[field] in arabic, row[field]


def test_the_restaurant_patch_adds_both_apps_and_is_listed():
	import os
	root = os.path.dirname(os.path.dirname(__file__))
	src = open(os.path.join(root, "patches", "add_restaurant_apps.py"), encoding="utf-8").read()
	assert 'add_missing_default_app("restaurant")' in src and 'add_missing_default_app("kitchen")' in src
	assert "ledgerx_mobile.patches.add_restaurant_apps" in open(os.path.join(root, "patches.txt"), encoding="utf-8").read().split()
